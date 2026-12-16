# Panduan deploy (mengikuti Modul Pertemuan 14 - Deploy Online)

Urutan sama dengan modul: Bagian 1 deploy kontrak ke Sepolia -> Bagian 2 hubungkan Streamlit -> Bagian 3 hosting.
Penyebab error "No module named 'web3'" sebelumnya: tidak ada requirements.txt (sudah ada di paket ini).

## Soal akun MetaMask (yang membingungkan)
- **Jaringan itu pengaturan global MetaMask**, bukan per akun. Pilih **Sepolia sekali** di pojok atas, semua akun ikut.
- **Add account** membuat akun baru otomatis bernama "Account 2" dst. Tidak wajib ganti nama, tidak perlu atur jaringan ulang.
- Modul menyuruh Import account dari akun Hardhat (Akun #0). Boleh untuk praktikum, TAPI private key Hardhat diketahui publik:
  siapa pun bisa memakai wallet itu di Sepolia, termasuk menjadi owner/authority kontrakmu, dan ETH-nya sering disapu bot.
  Lebih aman: pakai **Add account** (akun baru) sebagai deployer. Modul juga mengizinkan ("buat wallet atau pilih wallet testing").
  Wallet deployer = owner = authority kampus di aplikasi.

## Bagian 1 - Deploy kontrak ke Sepolia
1. MetaMask: pilih jaringan **Sepolia** (aktifkan "Show test networks" kalau tidak muncul). Salin alamat akun.
2. Faucet: https://cloud.google.com/application/web3/faucet/ethereum/sepolia , tempel alamat, klaim ETH.
3. RPC: daftar di https://www.alchemy.com/ -> Create app (Ethereum, Sepolia) -> salin HTTPS URL
   (atau pakai https://ethereum-sepolia-rpc.publicnode.com tanpa daftar).
4. Di folder proyek: `npm install` lalu `npm install dotenv`, salin `.env.example` jadi `.env`, isi:
   `SEPOLIA_RPC_URL=...` dan `DEPLOYER_PRIVATE_KEY=...` (private key akun tadi: titik tiga akun -> Account details -> Show private key).
   `.env` sudah ada di `.gitignore`. Jangan kirim isinya ke siapa pun.
5. `npx hardhat compile`
6. `npx hardhat run scripts/deploy.js --network sepolia`
   Catat **alamat kontrak** dan **DEPLOY_BLOCK** yang dicetak. File `abi/ValiditasIjazah.json` ikut dibuat otomatis (ini ABI-nya).
7. Verifikasi: buka https://sepolia.etherscan.io/ , tempel alamat kontrak, cek transaksi deploy = Success.

## Bagian 2 - Streamlit ke Sepolia (uji lokal)
1. Buat `.streamlit/secrets.toml` (jangan di-commit), isi seperti `secrets.toml.example`:
   ```
   SEPOLIA_RPC_URL = "https://eth-sepolia.g.alchemy.com/v2/API_KEY_ANDA"
   CONTRACT_ADDRESS = "0xALAMAT_KONTRAK"
   DEPLOY_BLOCK = "12345678"
   ```
   Nilai berupa angka/teks sungguhan, bukan kalimat petunjuk.
2. `python -m venv venv`, aktifkan (`venv\Scripts\activate`), `pip install -r requirements.txt`, `streamlit run app_metamask.py`.
3. Sidebar harus "Terhubung", lalu klik Hubungkan MetaMask (akun deployer, jaringan Sepolia).

## Bagian 3 - Hosting
1. GitHub: `git init`, `git add .`, `git commit -m "Initial"`, `git remote add origin URL`, `git branch -M main`, `git push -u origin main`.
   Periksa repo: tidak boleh ada `.env` / `secrets.toml`. Folder `abi/` dan `requirements.txt` HARUS ada.
2. https://share.streamlit.io/ -> Create app -> repo, branch main, file `app_metamask.py` (path lengkap kalau di subfolder).
   Advanced settings -> Python 3.12.
3. Secrets: isi 3 baris di atas (+ `APP_URL` opsional). Deploy.
4. Uji online: hubungkan MetaMask di Sepolia, registrasi, terbitkan, verifikasi, cabut; cek hash transaksi di Sepolia Etherscan.
5. Update: edit -> `git add .` -> `git commit -m "Update"` -> `git push` (redeploy otomatis).

## Peringatan
- Data di blockchain publik permanen & terbuka; kontrak versi awal menyimpan nama/NIM/IPK. Pakai data fiktif.
- Kalau kontrak diubah, deploy ulang lalu perbarui `abi/` dan CONTRACT_ADDRESS.
- Belum diuji di Sepolia/Streamlit Cloud sungguhan (hanya simulasi).

## Catatan pemakaian (revisi)
- Dropdown "Wallet mahasiswa" berisi akun MetaMask yang diizinkan ke aplikasi. Untuk menambah akun: sidebar -> "Ganti / izinkan akun lain" -> centang akun yang mau dipakai. Atau pilih "Ketik alamat lain".
- Hasil transaksi muncul sebagai jendela pop-up sekali tampil; tutup dengan X atau Esc.
- Akun yang mengklaim ijazah harus akun yang didaftarkan kampus DAN punya sedikit Sepolia ETH untuk gas (minta di faucet).
- Peringatan merah MetaMask "Request from" untuk alamat streamlit.app adalah peringatan bawaan MetaMask untuk situs yang belum dikenal. Cek "Interacting with" = alamat kontrakmu, lalu Review alert -> Confirm.

## Dashboard error "400 Client Error: Bad Request"
RPC gratis (Alchemy Free) membatasi `eth_getLogs` maksimal 10 block per permintaan. Aplikasi sekarang mencoba beberapa cara otomatis
(rentang penuh, potongan kecil, lalu RPC publik cadangan). Tetap isi `DEPLOY_BLOCK` dengan nomor block deploy (bukan 0) supaya cepat.
