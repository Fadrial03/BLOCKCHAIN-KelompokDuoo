// =====================================================================
// SALINAN VERSI LAMA (RENTAN) - HANYA UNTUK BUKTI AUDIT. JANGAN DI-DEPLOY.
// Dipakai test/audit-kelompok.js untuk membuktikan temuan pada versi awal.
// =====================================================================
// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

contract ValiditasIjazahRentan {
    address public immutable owner;

    // SHA-256 dari file kosong. Ditolak karena file kosong apa pun akan "lolos" verifikasi.
    bytes32 private constant HASH_FILE_KOSONG =
        0xe3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855;

    // 1. Enum status akademik
    enum StatusAkademik {
        AKTIF,   // "Mahasiswa Aktif"
        LULUS    // "Lulusan S1"
    }

    // 2. Struct tipe data kustom
    struct Mahasiswa {
        string nim;
        string nama;
        string programStudi;
        string universitas;
        uint256 tahunMasuk;
        address wallet;          // wallet pemilik ijazah (untuk klaim)
        StatusAkademik status;
        bool terdaftar;
    }

    struct Ijazah {
        string certificateId;
        string nim;
        uint256 ipk;             // disimpan x100 (3.85 -> 385); tampilan desimal lewat lihatDetailIjazah()
        string tanggalLulus;
        bytes32 documentHash;    // SHA-256 dari PDF ijazah
        address penerbit;
        uint256 timestamp;
        bool diklaim;
        bool dicabut;
        bool ada;
    }

    // 3. Mapping
    mapping(string => Mahasiswa) public daftarMahasiswa;   // nim => data mahasiswa
    mapping(string => Ijazah) public daftarIjazah;         // certificateId => data ijazah
    mapping(bytes32 => bool) public hashSudahTerdaftar;    // cegah dokumen yang sama didaftarkan 2x

    // Proof of Authority: hanya alamat terdaftar yang boleh menulis data
    mapping(address => bool) public isAuthority;
    mapping(address => string) public namaAuthority;

    // 4. Events (string tidak di-index supaya nilainya terbaca di log)
    event AuthorityDitambahkan(address indexed authority, string nama);
    event AuthorityDihapus(address indexed authority);
    event MahasiswaDiregistrasi(string nim, string nama, address indexed oleh);
    event IjazahDiterbitkan(string certificateId, string nim, bytes32 documentHash, address indexed penerbit);
    event IjazahDiklaim(string certificateId, address indexed pemilik);
    event IjazahDicabut(string certificateId, string alasan, address indexed oleh);

    // 5. Custom errors
    error HanyaOwner();
    error HanyaAuthority();
    error BukanPemilikIjazah();
    error AlamatTidakValid();
    error InputKosong();
    error FormatIpkTidakValid();
    error HashTidakValid();
    error MahasiswaSudahTerdaftar(string nim);
    error MahasiswaTidakAda(string nim);
    error MahasiswaSudahLulus(string nim);
    error IjazahSudahAda(string certificateId);
    error IjazahTidakAda(string certificateId);
    error IjazahSudahDiklaim(string certificateId);
    error IjazahSudahDicabut(string certificateId);
    error DokumenSudahTerdaftar(bytes32 documentHash);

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
    // Manajemen Authority (Kemdikbud, LLDIKTI, FASTIH, dst.)
    // ---------------------------------------------------------
    function tambahAuthority(address authority, string memory nama) external onlyOwner {
        if (authority == address(0)) revert AlamatTidakValid();
        if (bytes(nama).length == 0) revert InputKosong();

        isAuthority[authority] = true;
        namaAuthority[authority] = nama;
        emit AuthorityDitambahkan(authority, nama);
    }

    function hapusAuthority(address authority) external onlyOwner {
        // owner tidak boleh mencabut dirinya sendiri agar kontrak tidak terkunci
        if (authority == owner) revert AlamatTidakValid();

        isAuthority[authority] = false;
        emit AuthorityDihapus(authority);
    }

    // ---------------------------------------------------------
    // Aksi 1: Registrasi Mahasiswa (actor: Universitas)
    // ---------------------------------------------------------
    function registrasiMahasiswa(
        string memory nim,
        string memory nama,
        string memory programStudi,
        string memory universitas,
        uint256 tahunMasuk,
        address wallet
    ) external onlyAuthority {
        if (bytes(nim).length == 0 || bytes(nama).length == 0) revert InputKosong();
        if (wallet == address(0)) revert AlamatTidakValid();
        if (daftarMahasiswa[nim].terdaftar) revert MahasiswaSudahTerdaftar(nim);
        require(tahunMasuk >= 1900 && tahunMasuk <= 2100, "Tahun masuk tidak valid");

        Mahasiswa storage mhs = daftarMahasiswa[nim];
        mhs.nim = nim;
        mhs.nama = nama;
        mhs.programStudi = programStudi;
        mhs.universitas = universitas;
        mhs.tahunMasuk = tahunMasuk;
        mhs.wallet = wallet;
        mhs.status = StatusAkademik.AKTIF;
        mhs.terdaftar = true;

        emit MahasiswaDiregistrasi(nim, nama, msg.sender);
    }

    // ---------------------------------------------------------
    // Aksi 2: Terbitkan Ijazah (actor: Universitas / Authority)
    // ipk berupa teks desimal, contoh: "3.85" atau "3,85"
    // ---------------------------------------------------------
    function terbitkanIjazah(
        string memory certificateId,
        string memory nim,
        string memory ipk,
        string memory tanggalLulus,
        bytes32 documentHash
    ) external onlyAuthority {
        if (bytes(certificateId).length == 0) revert InputKosong();
        if (documentHash == bytes32(0) || documentHash == HASH_FILE_KOSONG) revert HashTidakValid();

        Mahasiswa storage mhs = daftarMahasiswa[nim];
        if (!mhs.terdaftar) revert MahasiswaTidakAda(nim);
        if (mhs.status == StatusAkademik.LULUS) revert MahasiswaSudahLulus(nim);
        if (daftarIjazah[certificateId].ada) revert IjazahSudahAda(certificateId);
        if (hashSudahTerdaftar[documentHash]) revert DokumenSudahTerdaftar(documentHash);

        uint256 ipkNilai = _parseIpk(ipk);

        Ijazah storage ijz = daftarIjazah[certificateId];
        ijz.certificateId = certificateId;
        ijz.nim = nim;
        ijz.ipk = ipkNilai;
        ijz.tanggalLulus = tanggalLulus;
        ijz.documentHash = documentHash;
        ijz.penerbit = msg.sender;
        ijz.timestamp = block.timestamp;
        ijz.ada = true;

        hashSudahTerdaftar[documentHash] = true;
        mhs.status = StatusAkademik.LULUS;   // Mahasiswa Aktif -> Lulusan S1

        emit IjazahDiterbitkan(certificateId, nim, documentHash, msg.sender);
    }

    // ---------------------------------------------------------
    // Aksi 3: Klaim Kredensial Ijazah (actor: Mahasiswa / Alumni)
    // ---------------------------------------------------------
    function klaimIjazah(string memory certificateId) external {
        Ijazah storage ijz = daftarIjazah[certificateId];

        if (!ijz.ada) revert IjazahTidakAda(certificateId);
        if (ijz.dicabut) revert IjazahSudahDicabut(certificateId);
        if (ijz.diklaim) revert IjazahSudahDiklaim(certificateId);
        if (msg.sender != daftarMahasiswa[ijz.nim].wallet) revert BukanPemilikIjazah();

        ijz.diklaim = true;
        emit IjazahDiklaim(certificateId, msg.sender);
    }

    // ---------------------------------------------------------
    // Pencabutan ijazah (dibatalkan / terbukti bermasalah)
    // ---------------------------------------------------------
    function cabutIjazah(string memory certificateId, string memory alasan) external onlyAuthority {
        if (bytes(alasan).length == 0) revert InputKosong();

        Ijazah storage ijz = daftarIjazah[certificateId];
        if (!ijz.ada) revert IjazahTidakAda(certificateId);
        if (ijz.dicabut) revert IjazahSudahDicabut(certificateId);

        ijz.dicabut = true;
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

    // Detail ijazah untuk verifikator (IPK ditampilkan desimal, contoh "3.85")
    function lihatDetailIjazah(string memory certificateId)
        external
        view
        returns (
            string memory nim,
            string memory nama,
            string memory ipk,
            string memory tanggalLulus
        )
    {
        Ijazah storage ijz = daftarIjazah[certificateId];
        if (!ijz.ada) revert IjazahTidakAda(certificateId);

        return (
            ijz.nim,
            daftarMahasiswa[ijz.nim].nama,
            _formatIpk(ijz.ipk),
            ijz.tanggalLulus
        );
    }

    // Status penerbitan ijazah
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
    // Helper: teks "3.85" / "3,85" / "4" -> angka x100 (385 / 385 / 400)
    // ---------------------------------------------------------
    function _parseIpk(string memory ipk) internal pure returns (uint256) {
        bytes memory b = bytes(ipk);
        if (b.length == 0 || b.length > 4) revert FormatIpkTidakValid();

        uint256 bulat = 0;
        uint256 pecahan = 0;
        uint256 digitPecahan = 0;
        bool adaPemisah = false;

        for (uint256 i = 0; i < b.length; i++) {
            uint8 c = uint8(b[i]);

            if (c == 46 || c == 44) {                       // '.' atau ','
                if (adaPemisah || i == 0) revert FormatIpkTidakValid();
                adaPemisah = true;
            } else if (c >= 48 && c <= 57) {                // '0'..'9'
                uint256 digit = c - 48;
                if (!adaPemisah) {
                    bulat = bulat * 10 + digit;
                } else {
                    if (digitPecahan >= 2) revert FormatIpkTidakValid();
                    pecahan = pecahan * 10 + digit;
                    digitPecahan++;
                }
            } else {
                revert FormatIpkTidakValid();
            }
        }

        if (adaPemisah && digitPecahan == 0) revert FormatIpkTidakValid();   // contoh "3."
        if (digitPecahan == 1) pecahan = pecahan * 10;                       // "3.8" -> 3.80

        uint256 total = bulat * 100 + pecahan;
        if (total == 0 || total > 400) revert FormatIpkTidakValid();
        return total;
    }

    // Helper: 385 -> "3.85"
    function _formatIpk(uint256 nilai) internal pure returns (string memory) {
        uint256 pecahan = nilai % 100;
        string memory nol = "";
        if (pecahan < 10) nol = "0";   // 3.05 bukan 3.5
        return string(abi.encodePacked(_toString(nilai / 100), ".", nol, _toString(pecahan)));
    }

    function _toString(uint256 v) internal pure returns (string memory) {
        if (v == 0) return "0";
        uint256 temp = v;
        uint256 digits;
        while (temp != 0) {
            digits++;
            temp /= 10;
        }
        bytes memory buffer = new bytes(digits);
        while (v != 0) {
            digits--;
            buffer[digits] = bytes1(uint8(48 + (v % 10)));
            v /= 10;
        }
        return string(buffer);
    }

    // ---------------------------------------------------------
    // CATAT VERIFIKASI: pengecekan yang dicatat permanen di blockchain.
    // Dipanggil lewat TRANSAKSI (wallet menandatangani), sehingga tercatat
    // siapa yang memverifikasi, ijazah apa, dan hasilnya. Boleh dipanggil siapa saja.
    // cekStatusIjazah / verifikasiIjazah tetap gratis (view) untuk pengecekan cepat.
    // ---------------------------------------------------------
    event IjazahDiverifikasi(string certificateId, address indexed verifikator, bytes32 documentHash, bool valid);

    uint256 public totalVerifikasi;

    function catatVerifikasi(string memory certificateId, bytes32 documentHash) external returns (bool) {
        Ijazah storage ijz = daftarIjazah[certificateId];
        bool valid = ijz.ada && !ijz.dicabut && ijz.documentHash == documentHash;
        totalVerifikasi += 1;
        emit IjazahDiverifikasi(certificateId, msg.sender, documentHash, valid);
        return valid;
    }
}
