
const fs = require("fs");
const solc = require("solc");

// Membaca kontrak ijazah asli
const source = fs.readFileSync(
    "contracts/ValiditasIjazah.sol",
    "utf8"
);

const input = {
    language: "Solidity",
    sources: {
        "ValiditasIjazah.sol": {
            content: source
        }
    },
    settings: {
        modelChecker: {
            engine: "bmc",
            targets: ["assert"],
            solvers: ["z3"],
            showProvedSafe: true,
            showUnproved: true,
            showUnsupported: true
        },
        outputSelection: {
            "*": {
                "*": ["abi"]
            }
        }
    }
};

const output = JSON.parse(
    solc.compile(JSON.stringify(input))
);

console.log("Compiler:", solc.version());
console.log("Hasil SMTChecker:");

if (output.errors) {
    output.errors.forEach(error => {
        console.log(error.formattedMessage);
    });
} else {
    console.log("Tidak ada pesan error atau peringatan.");
}
