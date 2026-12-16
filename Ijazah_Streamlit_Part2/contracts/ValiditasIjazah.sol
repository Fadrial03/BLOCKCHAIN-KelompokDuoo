// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

/**
 * ValiditasIjazah v2 (hasil audit keamanan)
 *
 * Perubahan utama dibanding v1:
 *  - PRIVASI (F1): nama, NIM, IPK, tanggal lulus, prodi, universitas TIDAK lagi disimpan
 *    atau dipancarkan on-chain. Semua itu sudah ada di dalam PDF ijazah, dan keaslian PDF
 *    dibuktikan lewat documentHash. Mahasiswa dikenali lewat idMahasiswa = HMAC-SHA256(NIM, pepper
 *    rahasia kampus) yang dihitung di aplikasi, sehingga NIM tidak bisa ditebak dari data publik.
 *  - AKSES (A2/E3): cabutIjazah hanya oleh penerbit asli atau owner; kepemilikan bisa dipindah
 *    dengan prosedur dua langkah (ajukan lalu terima); hapusAuthority membersihkan data.
 *  - LOGIKA (D2): pencabutan membuka kembali kemungkinan penerbitan ulang (koreksi) tanpa
 *    mengizinkan PDF yang sama dipakai lagi.
 *  - INPUT (D1): panjang ID dan alasan dibatasi, hash dan alamat divalidasi.
 *  - catatVerifikasi: hanya untuk ijazah yang ada, dan satu catatan per (wallet, ijazah, hasil).
 */
contract ValiditasIjazah {
    address public immutable owner;
    address public pendingOwner;

    // SHA-256 dari file kosong. Ditolak karena file kosong apa pun akan "lolos" verifikasi.
    bytes32 private constant HASH_FILE_KOSONG =
        0xe3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855;

    uint256 public constant MAKS_ID = 64;        // panjang maksimum nomor ijazah (byte)
    uint256 public constant MAKS_NAMA = 64;      // panjang maksimum nama authority
    uint256 public constant MAKS_ALASAN = 140;   // panjang maksimum alasan pencabutan

    enum StatusAkademik {
        AKTIF,   // belum punya ijazah yang berlaku
        LULUS    // punya ijazah yang berlaku
    }

    // idMahasiswa = HMAC-SHA256(NIM, pepper) dihitung di aplikasi. Tidak ada data pribadi di sini.
    struct Mahasiswa {
        address wallet;          // wallet pemilik ijazah (untuk klaim)
        StatusAkademik status;
        bool terdaftar;
    }

    struct Ijazah {
        bytes32 idMahasiswa;
        bytes32 documentHash;    // SHA-256 dari PDF ijazah (PDF memuat nama, NIM, IPK)
        address penerbit;
        uint256 timestamp;
        bool diklaim;
        bool dicabut;
        bool ada;
    }

    mapping(bytes32 => Mahasiswa) public daftarMahasiswa;  // idMahasiswa => data
    mapping(string => Ijazah) public daftarIjazah;         // certificateId => data ijazah
    mapping(bytes32 => bool) public hashSudahTerdaftar;    // cegah dokumen yang sama didaftarkan 2x

    // Proof of Authority: hanya alamat terdaftar yang boleh menulis data
    mapping(address => bool) public isAuthority;
    mapping(address => string) public namaAuthority;

    mapping(bytes32 => bool) private verifikasiTercatat;   // kunci (wallet, ijazah, hasil)
    uint256 public totalVerifikasi;

    // Events (string tidak di-index supaya nilainya terbaca di log)
    event AuthorityDitambahkan(address indexed authority, string nama);
    event AuthorityDihapus(address indexed authority);
    event KepemilikanDiajukan(address indexed dari, address indexed calon);
    event KepemilikanDipindah(address indexed lama, address indexed baru);
    event MahasiswaDiregistrasi(bytes32 indexed idMahasiswa, address indexed wallet, address indexed oleh);
    event IjazahDiterbitkan(string certificateId, bytes32 idMahasiswa, bytes32 documentHash, address indexed penerbit);
    event IjazahDiklaim(string certificateId, address indexed pemilik);
    event IjazahDicabut(string certificateId, string alasan, address indexed oleh);
    event IjazahDiverifikasi(string certificateId, address indexed verifikator, bytes32 documentHash, bool valid);

    // Custom errors
    error HanyaOwner();
    error HanyaPendingOwner();
    error HanyaAuthority();
    error HanyaPenerbitAtauOwner();
    error BukanPemilikIjazah();
    error BukanAuthority();
    error AlamatTidakValid();
    error InputKosong();
    error TeksTerlaluPanjang();
    error HashTidakValid();
    error MahasiswaSudahTerdaftar(bytes32 idMahasiswa);
    error MahasiswaTidakAda(bytes32 idMahasiswa);
    error MahasiswaSudahLulus(bytes32 idMahasiswa);
    error IjazahSudahAda(string certificateId);
    error IjazahTidakAda(string certificateId);
    error IjazahSudahDiklaim(string certificateId);
    error IjazahSudahDicabut(string certificateId);
    error DokumenSudahTerdaftar(bytes32 documentHash);
    error VerifikasiSudahTercatat();

    constructor() {
        owner = msg.sender;
        isAuthority[msg.sender] = true;
        namaAuthority[msg.sender] = "UINSSC";
        emit AuthorityDitambahkan(msg.sender, "UINSSC");
    }

    modifier onlyOwner() {
        if (msg.sender != owner) revert HanyaOwner();
        _;
    }

    modifier onlyAuthority() {
        if (!isAuthority[msg.sender]) revert HanyaAuthority();
        _;
    }

    // ---------------------------------------------------------
    // Manajemen Authority dan kepemilikan
    // ---------------------------------------------------------
    function tambahAuthority(address authority, string memory nama) external onlyOwner {
        if (authority == address(0)) revert AlamatTidakValid();
        if (bytes(nama).length == 0) revert InputKosong();
        if (bytes(nama).length > MAKS_NAMA) revert TeksTerlaluPanjang();

        isAuthority[authority] = true;
        namaAuthority[authority] = nama;
        emit AuthorityDitambahkan(authority, nama);
    }

    function hapusAuthority(address authority) external onlyOwner {
        // owner tidak boleh mencabut dirinya sendiri agar kontrak tidak terkunci
        if (authority == owner) revert AlamatTidakValid();
        if (!isAuthority[authority]) revert BukanAuthority();

        isAuthority[authority] = false;
        delete namaAuthority[authority];
        emit AuthorityDihapus(authority);
    }

    // Pemindahan owner dua langkah: owner mengajukan, calon owner menerima dengan wallet-nya sendiri.
    // Mencegah owner berpindah ke alamat salah ketik. Mengajukan address(0) = membatalkan pengajuan.
    function ajukanOwnerBaru(address calon) external onlyOwner {
        if (calon == owner) revert AlamatTidakValid();
        pendingOwner = calon;
        emit KepemilikanDiajukan(msg.sender, calon);
    }

    function terimaKepemilikan() external {
        if (msg.sender != pendingOwner) revert HanyaPendingOwner();

        address lama = owner;
        owner = msg.sender;
        pendingOwner = address(0);
        isAuthority[msg.sender] = true;
        if (bytes(namaAuthority[msg.sender]).length == 0) namaAuthority[msg.sender] = "Owner";

        emit KepemilikanDipindah(lama, msg.sender);
    }

    // ---------------------------------------------------------
    // Aksi 1: Registrasi Mahasiswa (actor: Universitas)
    // idMahasiswa = HMAC-SHA256(NIM, pepper) dari aplikasi, bukan NIM mentah.
    // ---------------------------------------------------------
    function registrasiMahasiswa(bytes32 idMahasiswa, address wallet) external onlyAuthority {
        if (idMahasiswa == bytes32(0)) revert InputKosong();
        if (wallet == address(0)) revert AlamatTidakValid();
        if (daftarMahasiswa[idMahasiswa].terdaftar) revert MahasiswaSudahTerdaftar(idMahasiswa);

        Mahasiswa storage mhs = daftarMahasiswa[idMahasiswa];
        mhs.wallet = wallet;
        mhs.status = StatusAkademik.AKTIF;
        mhs.terdaftar = true;

        emit MahasiswaDiregistrasi(idMahasiswa, wallet, msg.sender);
    }

    // ---------------------------------------------------------
    // Aksi 2: Terbitkan Ijazah (actor: Universitas / Authority)
    // ---------------------------------------------------------
    function terbitkanIjazah(
        string memory certificateId,
        bytes32 idMahasiswa,
        bytes32 documentHash
    ) external onlyAuthority {
        uint256 panjang = bytes(certificateId).length;
        if (panjang == 0) revert InputKosong();
        if (panjang > MAKS_ID) revert TeksTerlaluPanjang();
        if (documentHash == bytes32(0) || documentHash == HASH_FILE_KOSONG) revert HashTidakValid();

        Mahasiswa storage mhs = daftarMahasiswa[idMahasiswa];
        if (!mhs.terdaftar) revert MahasiswaTidakAda(idMahasiswa);
        if (mhs.status == StatusAkademik.LULUS) revert MahasiswaSudahLulus(idMahasiswa);
        if (daftarIjazah[certificateId].ada) revert IjazahSudahAda(certificateId);
        if (hashSudahTerdaftar[documentHash]) revert DokumenSudahTerdaftar(documentHash);

        Ijazah storage ijz = daftarIjazah[certificateId];
        ijz.idMahasiswa = idMahasiswa;
        ijz.documentHash = documentHash;
        ijz.penerbit = msg.sender;
        ijz.timestamp = block.timestamp;
        ijz.ada = true;

        hashSudahTerdaftar[documentHash] = true;
        mhs.status = StatusAkademik.LULUS;   // Mahasiswa Aktif -> Lulusan

        emit IjazahDiterbitkan(certificateId, idMahasiswa, documentHash, msg.sender);
    }

    // ---------------------------------------------------------
    // Aksi 3: Klaim Kredensial Ijazah (actor: Mahasiswa / Alumni)
    // ---------------------------------------------------------
    function klaimIjazah(string memory certificateId) external {
        Ijazah storage ijz = daftarIjazah[certificateId];

        if (!ijz.ada) revert IjazahTidakAda(certificateId);
        if (ijz.dicabut) revert IjazahSudahDicabut(certificateId);
        if (ijz.diklaim) revert IjazahSudahDiklaim(certificateId);
        if (msg.sender != daftarMahasiswa[ijz.idMahasiswa].wallet) revert BukanPemilikIjazah();

        ijz.diklaim = true;
        emit IjazahDiklaim(certificateId, msg.sender);
    }

    // ---------------------------------------------------------
    // Pencabutan ijazah (dibatalkan / salah terbit / terbukti bermasalah)
    // Hanya penerbit asli atau owner. Alasan bersifat publik dan permanen:
    // jangan menulis nama atau data pribadi.
    // ---------------------------------------------------------
    function cabutIjazah(string memory certificateId, string memory alasan) external onlyAuthority {
        if (bytes(alasan).length == 0) revert InputKosong();
        if (bytes(alasan).length > MAKS_ALASAN) revert TeksTerlaluPanjang();

        Ijazah storage ijz = daftarIjazah[certificateId];
        if (!ijz.ada) revert IjazahTidakAda(certificateId);
        if (ijz.dicabut) revert IjazahSudahDicabut(certificateId);
        if (msg.sender != ijz.penerbit && msg.sender != owner) revert HanyaPenerbitAtauOwner();

        ijz.dicabut = true;
        // Buka kembali kemungkinan penerbitan ulang (koreksi). Hash dokumen lama tetap
        // tercatat di hashSudahTerdaftar, jadi PDF yang sama tidak bisa dipakai lagi.
        daftarMahasiswa[ijz.idMahasiswa].status = StatusAkademik.AKTIF;

        emit IjazahDicabut(certificateId, alasan, msg.sender);
    }

    // ---------------------------------------------------------
    // VALIDASI: inti deteksi pemalsuan
    // Hash PDF yang diajukan harus sama persis dengan hash di blockchain.
    // ---------------------------------------------------------
    function verifikasiIjazah(
        string memory certificateId,
        bytes32 documentHash
    ) external view returns (bool) {
        Ijazah storage ijz = daftarIjazah[certificateId];
        return ijz.ada && !ijz.dicabut && ijz.documentHash == documentHash;
    }

    // Versi dengan penjelasan hasil (enak untuk demo)
    function cekStatusIjazah(
        string memory certificateId,
        bytes32 documentHash
    ) external view returns (string memory) {
        Ijazah storage ijz = daftarIjazah[certificateId];

        if (!ijz.ada) return "TIDAK DITEMUKAN";
        if (ijz.dicabut) return "DICABUT";
        if (ijz.documentHash != documentHash) return "TIDAK VALID: hash dokumen berbeda (kemungkinan dipalsukan)";
        return "VALID";
    }

    function ijazahAda(string memory certificateId) external view returns (bool) {
        return daftarIjazah[certificateId].ada;
    }

    // Status penerbitan ijazah (tanpa data pribadi)
    function lihatStatusIjazah(string memory certificateId)
        external
        view
        returns (
            bytes32 documentHash,
            address penerbit,
            uint256 waktuTerbit,
            bool diklaim,
            bool dicabut
        )
    {
        Ijazah storage ijz = daftarIjazah[certificateId];
        if (!ijz.ada) revert IjazahTidakAda(certificateId);

        return (ijz.documentHash, ijz.penerbit, ijz.timestamp, ijz.diklaim, ijz.dicabut);
    }

    // ---------------------------------------------------------
    // CATAT VERIFIKASI: pengecekan yang dicatat permanen di blockchain.
    // Dipanggil lewat TRANSAKSI (wallet menandatangani), sehingga tercatat
    // siapa yang memverifikasi, ijazah apa, dan hasilnya.
    // Hanya untuk ijazah yang ada, dan satu catatan per (wallet, ijazah, hasil)
    // supaya statistik dan log tidak bisa digelembungkan dengan panggilan berulang.
    // ---------------------------------------------------------
    function catatVerifikasi(string memory certificateId, bytes32 documentHash) external returns (bool) {
        Ijazah storage ijz = daftarIjazah[certificateId];
        if (!ijz.ada) revert IjazahTidakAda(certificateId);

        bool valid = !ijz.dicabut && ijz.documentHash == documentHash;
        bytes32 kunci = keccak256(abi.encode(msg.sender, certificateId, valid));
        if (verifikasiTercatat[kunci]) revert VerifikasiSudahTercatat();
        verifikasiTercatat[kunci] = true;

        uint256 totalSebelumnya = totalVerifikasi;

        totalVerifikasi += 1;
        assert(totalVerifikasi == totalSebelumnya + 1);
        emit IjazahDiverifikasi(certificateId, msg.sender, documentHash, valid);
        return valid;
    }
}
