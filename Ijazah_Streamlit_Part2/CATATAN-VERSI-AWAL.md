# Versi awal (tampilan dan kontrak seperti semula)

## Berkas dalam paket ini
| Berkas | Isi |
|---|---|
| contracts/ValiditasIjazah.sol | kontrak AWAL, identik dengan yang Anda kirim |
| app_metamask.py | aplikasi AWAL + satu perubahan: `kontrak=alamat_cs` pada baris 627 |
| komponen_metamask/index.html | jembatan MetaMask dengan pagar keamanan (tampilan sama, font Google dikembalikan) |
| contracts/audit/ValiditasIjazahRentan.sol | salinan kontrak awal untuk bukti audit |
| test/audit-kelompok.js | 5 tes bukti temuan pada versi awal |
| .streamlit/config.toml, .gitignore, .env.example | pengamanan tanpa mengubah tampilan |

## Cara menerapkan
1. Timpa berkas di folder proyek dengan isi paket ini.
2. Pastikan baris pragma kedua file .sol tepat satu baris: `pragma solidity ^0.8.20;`
   dan `address public owner;` tanpa kata `immutable` (jangan biarkan editor mengubahnya).
3. `npx hardhat compile`, lalu restart `npx hardhat node` dan deploy ulang. Chain baru kosong.
4. `streamlit run app_metamask.py`. File `.env` / NIM_PEPPER tidak diperlukan di versi ini.

## Yang tetap menjadi temuan pada versi ini (catat di lembar audit)
- F1: nama, NIM, IPK, tanggal lulus, prodi tersimpan publik dan permanen di blockchain, dan ID ijazah berurutan bisa ditebak.
- D2: setelah ijazah dicabut, mahasiswa tidak bisa diterbitkan ulang.
- A2: authority mana pun bisa mencabut ijazah penerbit lain.
- D1: tanggal lulus, prodi dan universitas tidak divalidasi di kontrak.
- catatVerifikasi terbuka untuk siapa saja dan tidak mengecek ijazah itu ada.
Bukti dari tiap temuan ada di test/audit-kelompok.js. Rencana perbaikannya ada di paket sebelumnya (perbaikan.zip).

## Yang diperbaiki tanpa mengubah tampilan
- Jembatan MetaMask hanya menerima pesan dari aplikasi dan hanya meneruskan transaksi ke kontrak Anda tanpa ETH.
- config.toml: statistik dimatikan, batas unggah 10 MB, hanya lokal.
- .gitignore: .venv, __pycache__, deployment.json, .env.*, secrets.toml.
Font Google tetap dipakai agar tampilan sama; itu mengirim IP pengguna ke Google (risiko Rendah).
