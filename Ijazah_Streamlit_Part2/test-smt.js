
const solc = require("solc");

const source = `
pragma solidity ^0.8.26;

contract Test {
    function test(uint x) public pure returns (uint) {
        assert(x <= type(uint).max);
        return x;
    }
}
`;

const input = {
    language: "Solidity",
    sources: {
        "Test.sol": {
            content: source
        }
    },
    settings: {
        modelChecker: {
            engine: "bmc",
            targets: ["assert"],
            solvers: ["z3"],
            showProvedSafe: true,
            showUnproved: true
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

if (output.errors) {
    output.errors.forEach(error => {
        console.log(error.formattedMessage);
    });
}
