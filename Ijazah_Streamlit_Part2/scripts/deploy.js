const hre = require("hardhat");
const fs = require("fs");
const path = require("path");

async function main() {
  const contractName = "ValiditasIjazah";
  const net = await hre.ethers.provider.getNetwork();
  console.log(`Memulai deployment ${contractName} ke jaringan "${hre.network.name}" (chainId ${net.chainId})...`);

  const [deployer] = await hre.ethers.getSigners();
  console.log("Akun deployer (akan menjadi owner & authority pertama):", deployer.address);

  const ContractFactory = await hre.ethers.getContractFactory(contractName);
  const contract = await ContractFactory.deploy();

  await contract.waitForDeployment();
  const contractAddress = await contract.getAddress();
  const receipt = await contract.deploymentTransaction().wait();

  console.log("Deployment berhasil!");
  console.log("Alamat kontrak:", contractAddress);
  console.log("Block deploy  :", receipt.blockNumber);

  // deployment.json dipakai aplikasi saat dijalankan lokal
  const deploymentData = {
    contractName,
    address: contractAddress,
    network: hre.network.name,
    chainId: Number(net.chainId),
    deployBlock: receipt.blockNumber,
  };
  fs.writeFileSync(path.join(__dirname, "..", "deployment.json"), JSON.stringify(deploymentData, null, 2));
  console.log("Alamat kontrak disimpan ke deployment.json");

  // ABI disalin ke abi/ supaya ikut ke GitHub (artifacts/ tidak di-commit) dan bisa dibaca Streamlit Cloud
  const artifact = await hre.artifacts.readArtifact(contractName);
  const abiDir = path.join(__dirname, "..", "abi");
  fs.mkdirSync(abiDir, { recursive: true });
  fs.writeFileSync(path.join(abiDir, `${contractName}.json`), JSON.stringify({ contractName, abi: artifact.abi }, null, 2));
  console.log("ABI disimpan ke abi/" + contractName + ".json (commit berkas ini ke GitHub)");

  if (hre.network.name !== "localhost" && hre.network.name !== "hardhat") {
    console.log("\nIsi di Streamlit Secrets:");
    console.log(`  CONTRACT_ADDRESS = "${contractAddress}"`);
    console.log(`  DEPLOY_BLOCK = "${receipt.blockNumber}"`);
    console.log(`  CHAIN_ID = "${Number(net.chainId)}"`);
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
