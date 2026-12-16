// Memuat .env (SEPOLIA_RPC_URL, DEPLOYER_PRIVATE_KEY) bila ada. Pasang sekali: npm install dotenv
try { require("dotenv").config(); } catch (e) { /* dotenv belum terpasang: tidak apa-apa untuk jaringan lokal */ }
require("@nomicfoundation/hardhat-ethers");

module.exports = {
  solidity: {
    version: "0.8.28",
    settings: {
      evmVersion: "cancun",
      optimizer: {
        enabled: true,
        runs: 200,
      },
      // Blok modelChecker bawaan Anda dipertahankan. Butuh solver z3; tanpa z3 hanya muncul peringatan.
      modelChecker: {
        engine: "bmc",
        targets: ["assert"],
        showProvedSafe: true,
        showUnproved: true,
        showUnsupported: true,
        solvers: ["z3"],
      },
    },
  },
  networks: {
    localhost: {
      url: "http://127.0.0.1:8545",
      chainId: 31337,
    },
    // Testnet publik. Pakai wallet BARU khusus testnet (bukan akun bawaan Hardhat, bukan wallet berisi uang asli).
    sepolia: {
      url: process.env.SEPOLIA_RPC_URL || "",
      chainId: 11155111,
      accounts: process.env.DEPLOYER_PRIVATE_KEY ? [process.env.DEPLOYER_PRIVATE_KEY] : [],
    },
  },
};
