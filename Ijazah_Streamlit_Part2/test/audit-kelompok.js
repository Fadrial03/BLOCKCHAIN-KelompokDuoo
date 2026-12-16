// test/audit-kelompok.js
// Bukti audit keamanan. Jalankan: npx hardhat test test/audit-kelompok.js
// Paket ini memakai kontrak AWAL, jadi hanya bukti temuan (V1) yang disertakan.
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
