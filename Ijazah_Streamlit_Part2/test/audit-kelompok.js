// test/audit-kelompok.js
// Bukti audit keamanan (Pertemuan 13). Jalankan: npx hardhat test test/audit-kelompok.js
//
//  - Bagian "V1 RENTAN"  : membuktikan temuan pada versi awal (contracts/audit/ValiditasIjazahRentan.sol).
//                          Tes LULUS artinya serangan/kelemahan itu BENAR-BENAR terjadi di versi lama.
//  - Bagian "V2 PERBAIKAN": membuktikan kontrak sekarang (contracts/ValiditasIjazah.sol) menolaknya.
//
// Hanya memakai assert bawaan Node, tanpa hardhat-chai-matchers.

const assert = require("node:assert/strict");
const { ethers } = require("hardhat");

const h = (s) => ethers.keccak256(ethers.toUtf8Bytes(s));
// Di aplikasi: HMAC-SHA256(NIM, pepper). Untuk tes cukup nilai bytes32 apa pun yang bukan nol.
const idMhs = (nim) => h("pepper-uji|" + nim);

// Nama custom error dari sebuah transaksi yang gagal, atau null bila transaksi berhasil.
async function galat(promise, iface) {
  try {
    await promise;
    return null;
  } catch (e) {
    const data = e.data || (e.error && e.error.data) || (e.info && e.info.error && e.info.error.data);
    try {
      const pe = iface.parseError(data);
      if (pe) return pe.name;
    } catch (_) {}
    return "REVERT_TANPA_NAMA";
  }
}

async function pasang(nama) {
  const [owner, authB, mhsWallet, orang, orang2] = await ethers.getSigners();
  const k = await (await ethers.getContractFactory(nama)).deploy();
  await k.waitForDeployment();
  return { k, iface: k.interface, owner, authB, mhsWallet, orang, orang2 };
}

// =====================================================================
describe("V1 RENTAN (bukti temuan pada versi awal)", function () {
  let c;
  beforeEach(async () => {
    c = await pasang("ValiditasIjazahRentan");
  });

  it("F1: orang asing bisa membaca nama, NIM, IPK tanpa wallet terdaftar, dan ID berurutan bisa ditebak", async () => {
    const { k, owner, mhsWallet, orang2 } = c;
    await (await k.registrasiMahasiswa("2021001", "Budi Santoso", "Informatika", "UINSSC", 2021, mhsWallet.address)).wait();
    await (await k.terbitkanIjazah("IJZ-2025-001", "2021001", "3.85", "2025-08-20", h("pdf1"))).wait();

    const kr = k.connect(orang2); // bukan authority, bukan mahasiswa
    const d = await kr.lihatDetailIjazah("IJZ-2025-001");
    assert.equal(d[0], "2021001");
    assert.equal(d[1], "Budi Santoso");
    assert.equal(d[2], "3.85");
    const m = await kr.daftarMahasiswa("2021001");
    assert.equal(m.nama, "Budi Santoso");
    // enumerasi: tebak ID berikutnya
    await (await k.registrasiMahasiswa("2021002", "Siti Aminah", "Informatika", "UINSSC", 2021, owner.address)).wait();
    await (await k.terbitkanIjazah("IJZ-2025-002", "2021002", "3.10", "2025-08-20", h("pdf2"))).wait();
    const d2 = await kr.lihatDetailIjazah("IJZ-2025-002");
    assert.equal(d2[1], "Siti Aminah");
  });

  it("D2: ijazah salah dicabut, mahasiswa tidak bisa diterbitkan ulang (jalan buntu)", async () => {
    const { k, iface, mhsWallet } = c;
    await (await k.registrasiMahasiswa("2021003", "Andi", "TI", "UINSSC", 2021, mhsWallet.address)).wait();
    await (await k.terbitkanIjazah("IJZ-3", "2021003", "3.00", "2025-08-20", h("pdf-salah"))).wait();
    await (await k.cabutIjazah("IJZ-3", "salah file")).wait();
    assert.equal(await galat(k.terbitkanIjazah("IJZ-3B", "2021003", "3.00", "2025-08-20", h("pdf-benar")), iface), "MahasiswaSudahLulus");
  });

  it("A2: authority B bisa mencabut ijazah yang diterbitkan penerbit lain", async () => {
    const { k, owner, authB, mhsWallet } = c;
    await (await k.registrasiMahasiswa("2021004", "Rina", "TI", "UINSSC", 2021, mhsWallet.address)).wait();
    await (await k.terbitkanIjazah("IJZ-4", "2021004", "3.50", "2025-08-20", h("pdf4"))).wait(); // penerbit = owner
    await (await k.tambahAuthority(authB.address, "Authority B")).wait();
    await (await k.connect(authB).cabutIjazah("IJZ-4", "iseng")).wait(); // berhasil = kelemahan
    const st = await k.lihatStatusIjazah("IJZ-4");
    assert.equal(st.penerbit, owner.address);
    assert.equal(st.dicabut, true);
  });

  it("D1: kontrak menerima tanggal lulus sampah dan prodi/universitas kosong bila dipanggil langsung", async () => {
    const { k, mhsWallet } = c;
    await (await k.registrasiMahasiswa("2021005", "Dedi", "", "", 2021, mhsWallet.address)).wait();
    await (await k.terbitkanIjazah("IJZ-5", "2021005", "3.5", "bukan-tanggal!!", h("pdf5"))).wait();
    assert.equal((await k.lihatDetailIjazah("IJZ-5"))[3], "bukan-tanggal!!");
  });

  it("catatVerifikasi: statistik digelembungkan dengan ID yang tidak ada", async () => {
    const { k, orang2 } = c;
    const kr = k.connect(orang2);
    for (let i = 0; i < 10; i++) await (await kr.catatVerifikasi("ID-PALSU-" + i, h("x" + i))).wait();
    assert.equal(await k.totalVerifikasi(), 10n);
  });
});

// =====================================================================
describe("V2 PERBAIKAN (kontrak sekarang menolak semua di atas)", function () {
  let c, ID, HASH;
  beforeEach(async () => {
    c = await pasang("ValiditasIjazah");
    ID = idMhs("2021001");
    HASH = h("pdf-ijazah-1");
  });

  async function siapkan() {
    await (await c.k.registrasiMahasiswa(ID, c.mhsWallet.address)).wait();
    await (await c.k.terbitkanIjazah("IJZ-2025-001", ID, HASH)).wait();
  }

  it("F1: ABI dan event tidak memuat nama/NIM/IPK/tanggal, fungsi lihatDetailIjazah dihapus", async () => {
    const abi = JSON.parse(c.iface.formatJson());
    const terlarang = /nama$|^nim|ipk|tanggal|prodi|programstudi|universitas/i;
    const semuaInput = [];
    for (const f of abi) {
      for (const i of f.inputs || []) semuaInput.push(`${f.name}.${i.name}`);
      for (const o of f.outputs || []) semuaInput.push(`${f.name}->${o.name}`);
    }
    // "nama" milik authority (nama institusi, bukan data mahasiswa) dikecualikan
    const bocor = semuaInput
      .filter((x) => !/authority/i.test(x))
      .filter((x) => terlarang.test(x.split(/[.>-]+/).pop()));
    assert.deepEqual(bocor, []);
    assert.equal(abi.some((f) => f.name === "lihatDetailIjazah"), false);
  });

  it("F1: data publik hanya hash dan alamat, orang asing tidak mendapat data pribadi", async () => {
    await siapkan();
    const kr = c.k.connect(c.orang2);
    const m = await kr.daftarMahasiswa(ID);
    assert.equal(m.length, 3); // wallet, status, terdaftar
    const st = await kr.lihatStatusIjazah("IJZ-2025-001");
    assert.equal(st.documentHash, HASH);
    // NIM mentah tidak bisa dipakai sebagai kunci
    const m2 = await kr.daftarMahasiswa(h("2021001"));
    assert.equal(m2.terdaftar, false);
  });

  it("A1/A2: orang asing ditolak di semua fungsi penulisan", async () => {
    await siapkan();
    const ko = c.k.connect(c.orang);
    const { iface } = c;
    assert.equal(await galat(ko.tambahAuthority(c.orang.address, "x"), iface), "HanyaOwner");
    assert.equal(await galat(ko.ajukanOwnerBaru(c.orang.address), iface), "HanyaOwner");
    assert.equal(await galat(ko.registrasiMahasiswa(idMhs("9"), c.orang.address), iface), "HanyaAuthority");
    assert.equal(await galat(ko.terbitkanIjazah("X", ID, h("z")), iface), "HanyaAuthority");
    assert.equal(await galat(ko.cabutIjazah("IJZ-2025-001", "iseng"), iface), "HanyaAuthority");
    assert.equal(await galat(ko.klaimIjazah("IJZ-2025-001"), iface), "BukanPemilikIjazah");
  });

  it("A2: authority lain TIDAK bisa mencabut ijazah penerbit lain, penerbit asli dan owner bisa", async () => {
    const { k, iface, authB, owner } = c;
    await (await k.tambahAuthority(authB.address, "Authority B")).wait();
    await (await k.connect(authB).registrasiMahasiswa(ID, c.mhsWallet.address)).wait();
    await (await k.connect(authB).terbitkanIjazah("IJZ-B1", ID, HASH)).wait(); // penerbit = B

    // authority C (bukan penerbit, bukan owner)
    const [, , , , , authC] = await ethers.getSigners();
    await (await k.tambahAuthority(authC.address, "Authority C")).wait();
    assert.equal(await galat(k.connect(authC).cabutIjazah("IJZ-B1", "iseng"), iface), "HanyaPenerbitAtauOwner");

    await (await k.connect(authB).cabutIjazah("IJZ-B1", "salah terbit")).wait(); // penerbit asli
    assert.equal((await k.lihatStatusIjazah("IJZ-B1")).dicabut, true);

    // owner boleh mencabut ijazah penerbit lain
    const ID2 = idMhs("2021002");
    await (await k.connect(authB).registrasiMahasiswa(ID2, c.orang.address)).wait();
    await (await k.connect(authB).terbitkanIjazah("IJZ-B2", ID2, h("pdf-b2"))).wait();
    await (await k.connect(owner).cabutIjazah("IJZ-B2", "keputusan owner")).wait();
    assert.equal((await k.lihatStatusIjazah("IJZ-B2")).dicabut, true);
  });

  it("D2: setelah pencabutan bisa diterbitkan ulang, tetapi PDF lama tidak bisa dipakai lagi", async () => {
    const { k, iface } = c;
    await siapkan();
    assert.equal(await galat(k.terbitkanIjazah("IJZ-NEW", ID, h("pdf-lain")), iface), "MahasiswaSudahLulus"); // masih berlaku
    await (await k.cabutIjazah("IJZ-2025-001", "salah file PDF")).wait();
    assert.equal(await galat(k.klaimIjazah("IJZ-2025-001"), iface), "IjazahSudahDicabut");
    assert.equal(await galat(k.terbitkanIjazah("IJZ-NEW", ID, HASH), iface), "DokumenSudahTerdaftar");
    await (await k.terbitkanIjazah("IJZ-2025-001-R", ID, h("pdf-benar"))).wait();
    assert.equal(await k.verifikasiIjazah("IJZ-2025-001-R", h("pdf-benar")), true);
    assert.equal(await k.verifikasiIjazah("IJZ-2025-001", HASH), false); // yang lama tetap dicabut
  });

  it("D1: validasi input on-chain (panjang, nol, hash file kosong)", async () => {
    const { k, iface } = c;
    const HASH_KOSONG = "0xe3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
    assert.equal(await galat(k.registrasiMahasiswa(ethers.ZeroHash, c.orang.address), iface), "InputKosong");
    assert.equal(await galat(k.registrasiMahasiswa(ID, ethers.ZeroAddress), iface), "AlamatTidakValid");
    await (await k.registrasiMahasiswa(ID, c.mhsWallet.address)).wait();
    assert.equal(await galat(k.registrasiMahasiswa(ID, c.orang.address), iface), "MahasiswaSudahTerdaftar");
    assert.equal(await galat(k.terbitkanIjazah("", ID, HASH), iface), "InputKosong");
    assert.equal(await galat(k.terbitkanIjazah("A".repeat(65), ID, HASH), iface), "TeksTerlaluPanjang");
    assert.equal(await galat(k.terbitkanIjazah("OK", ID, ethers.ZeroHash), iface), "HashTidakValid");
    assert.equal(await galat(k.terbitkanIjazah("OK", ID, HASH_KOSONG), iface), "HashTidakValid");
    assert.equal(await galat(k.terbitkanIjazah("OK", idMhs("tidak-ada"), HASH), iface), "MahasiswaTidakAda");
    await (await k.terbitkanIjazah("A".repeat(64), ID, HASH)).wait(); // batas 64 masih boleh
    assert.equal(await galat(k.cabutIjazah("A".repeat(64), ""), iface), "InputKosong");
    assert.equal(await galat(k.cabutIjazah("A".repeat(64), "x".repeat(141)), iface), "TeksTerlaluPanjang");
    assert.equal(await galat(k.cabutIjazah("TIDAK-ADA", "alasan"), iface), "IjazahTidakAda");
  });

  it("catatVerifikasi: hanya ijazah yang ada, satu catatan per (wallet, ijazah, hasil)", async () => {
    const { k, iface, orang2 } = c;
    await siapkan();
    const kr = k.connect(orang2);
    assert.equal(await galat(kr.catatVerifikasi("ID-PALSU", h("x")), iface), "IjazahTidakAda");
    await (await kr.catatVerifikasi("IJZ-2025-001", HASH)).wait(); // valid
    assert.equal(await galat(kr.catatVerifikasi("IJZ-2025-001", HASH), iface), "VerifikasiSudahTercatat");
    await (await kr.catatVerifikasi("IJZ-2025-001", h("palsu-1"))).wait(); // hasil beda (tidak valid)
    assert.equal(await galat(kr.catatVerifikasi("IJZ-2025-001", h("palsu-2")), iface), "VerifikasiSudahTercatat"); // hash lain tak menambah
    assert.equal(await k.totalVerifikasi(), 2n);
  });

  it("E3: pemindahan owner dua langkah, hapusAuthority membersihkan data", async () => {
    const { k, iface, owner, authB, orang } = c;
    assert.equal(await galat(k.connect(orang).terimaKepemilikan(), iface), "HanyaPendingOwner");
    assert.equal(await galat(k.ajukanOwnerBaru(owner.address), iface), "AlamatTidakValid");
    await (await k.ajukanOwnerBaru(authB.address)).wait();
    assert.equal(await galat(k.connect(orang).terimaKepemilikan(), iface), "HanyaPendingOwner");
    await (await k.connect(authB).terimaKepemilikan()).wait();
    assert.equal(await k.owner(), authB.address);
    assert.equal(await k.isAuthority(authB.address), true);
    assert.equal(await k.pendingOwner(), ethers.ZeroAddress);
    // owner lama tidak lagi bisa mengelola authority
    assert.equal(await galat(k.tambahAuthority(orang.address, "x"), iface), "HanyaOwner");
    // owner baru boleh mencopot owner lama; nama ikut terhapus
    await (await k.connect(authB).hapusAuthority(owner.address)).wait();
    assert.equal(await k.isAuthority(owner.address), false);
    assert.equal(await k.namaAuthority(owner.address), "");
    // owner aktif tidak bisa dicopot, bukan-authority tidak bisa dicopot
    assert.equal(await galat(k.connect(authB).hapusAuthority(authB.address), iface), "AlamatTidakValid");
    assert.equal(await galat(k.connect(authB).hapusAuthority(orang.address), iface), "BukanAuthority");
  });

  it("B/E2: kontrak tidak menerima ether dan tidak punya fungsi berbahaya", async () => {
    const { k, orang } = c;
    await assert.rejects(orang.sendTransaction({ to: await k.getAddress(), value: 1n }));
    const nama = JSON.parse(k.interface.formatJson()).map((f) => f.name);
    for (const f of ["selfdestruct", "initialize", "renounceOwnership", "transferOwnership", "withdraw"]) {
      assert.equal(nama.includes(f), false, f);
    }
  });

  it("alur normal: terbit, klaim, verifikasi VALID / TIDAK VALID / TIDAK DITEMUKAN / DICABUT", async () => {
    const { k, mhsWallet } = c;
    await siapkan();
    await (await k.connect(mhsWallet).klaimIjazah("IJZ-2025-001")).wait();
    assert.equal(await k.cekStatusIjazah("IJZ-2025-001", HASH), "VALID");
    assert.match(await k.cekStatusIjazah("IJZ-2025-001", h("palsu")), /^TIDAK VALID/);
    assert.equal(await k.cekStatusIjazah("NOPE", HASH), "TIDAK DITEMUKAN");
    await (await k.cabutIjazah("IJZ-2025-001", "dibatalkan")).wait();
    assert.equal(await k.cekStatusIjazah("IJZ-2025-001", HASH), "DICABUT");
    assert.equal(await k.verifikasiIjazah("IJZ-2025-001", HASH), false);
  });
});
