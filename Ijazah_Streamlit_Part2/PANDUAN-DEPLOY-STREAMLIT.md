# Panduan deploy ke Streamlit Community Cloud

Kenapa sebelumnya error "No module named 'web3'": repo tidak punya `requirements.txt`,
jadi Streamlit Cloud tidak memasang web3. Selain itu node Hardhat lokal (127.0.0.1:8545)
tidak bisa diakses dari cloud, jadi kontrak harus ada di **testnet publik (Sepolia)**.

## PERINGATAN DATA
Blockchain publik = data permanen & terbuka. Kontrak versi awal menyimpan nama, NIM, IPK
apa adanya. Untuk deploy publik pakai **data fiktif** saja (atau versi `perbaikan` yang
tidak menyimpan data pribadi). Jangan pakai wallet berisi uang asli.

## Langkah
1. **Wallet testnet khusus**: buat akun baru di MetaMask (bukan akun utama). Ambil ETH Sepolia
   gratis dari faucet (cari "Sepolia faucet"). Wallet ini = deployer = authority/owner.
2. **RPC Sepolia**: daftar gratis di Alchemy atau Infura, salin URL RPC Sepolia (mengandung API key – rahasia).
3. Di komputer, isi `.env` (salin dari `.env.example`; file ini TIDAK boleh di-commit):
   `SEPOLIA_RPC_URL=...` dan `DEPLOYER_PRIVATE_KEY=...` (private key akun testnet tadi).
4. `npm install dotenv` lalu: `npx hardhat run scripts/deploy.js --network sepolia`
   Script mencetak nilai untuk Secrets (alamat kontrak, DEPLOY_BLOCK) dan menulis `abi/ValiditasIjazah.json`.
5. **Push ke GitHub**: `app_metamask.py`, `requirements.txt`, `abi/`, `komponen_metamask/`,
   `.streamlit/config.toml`, `contracts/`, `scripts/`, `hardhat.config.js`, `.gitignore`.
   Jangan: `.env`, `secrets.toml`, `node_modules`. Cek dengan `git status` sebelum commit.
6. **share.streamlit.io** → New app → pilih repo, file `app_metamask.py`.
   Advanced settings → Python 3.12. Isi **Secrets** (lihat `.streamlit/secrets.toml.example`):
   RPC_URL, CHAIN_ID="11155111", CHAIN_NAMA="Sepolia", CONTRACT_ADDRESS, DEPLOY_BLOCK, APP_URL.
7. Deploy / Reboot. Di MetaMask pilih jaringan Sepolia, lalu hubungkan akun deployer untuk peran Kampus.

## Catatan
- RPC key hanya dipakai server; browser memakai RPC publik (`RPC_BROWSER`), dan error disaring agar URL/key tidak tampil.
- Alchemy gratis membatasi rentang `eth_getLogs`: sudah ditangani lewat `LOG_CHUNK` (bawaan 2000 block) dan `DEPLOY_BLOCK`.
- Kalau kontrak diubah, deploy ulang → `abi/` dan alamat di Secrets harus diperbarui.
- PDF yang diunggah diproses di server Streamlit (hash dihitung di sana).
- Netlify tidak cocok: hanya hosting statis, tidak menjalankan Python/Streamlit.
