// SPDX-License-Identifier: MIT
// Copyright: The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274 / © 2026 The Architect / Cryptic News LLC. All Rights Reserved.
pragma solidity ^0.8.20;

/// @title QuantumGovernance
/// @notice Proposal + weighted-vote governance. "Quantum" naming is
///         thematic metadata only; voting is ordinary on-chain accounting.
///         Fresh source; not deployed.
contract QuantumGovernance {
    struct Proposal {
        address proposer;
        string title;
        string descriptionHash; // hash of off-chain text, never the text itself
        uint256 votesFor;
        uint256 votesAgainst;
        uint256 deadline;
        bool executed;
    }

    address public owner;
    uint256 public quorum;
    Proposal[] public proposals;
    mapping(address => uint256) public votingWeight;
    mapping(uint256 => mapping(address => bool)) public hasVoted;

    event ProposalCreated(uint256 indexed id, address indexed proposer, string title);
    event Voted(uint256 indexed id, address indexed voter, bool support, uint256 weight);
    event ProposalExecuted(uint256 indexed id, bool passed);
    event WeightSet(address indexed account, uint256 weight);

    modifier onlyOwner() {
        require(msg.sender == owner, "not owner");
        _;
    }

    constructor(uint256 quorum_) {
        owner = msg.sender;
        quorum = quorum_;
        votingWeight[msg.sender] = 1;
    }

    function setWeight(address account, uint256 weight) external onlyOwner {
        votingWeight[account] = weight;
        emit WeightSet(account, weight);
    }

    function setQuorum(uint256 quorum_) external onlyOwner {
        quorum = quorum_;
    }

    function createProposal(string calldata title, string calldata descriptionHash,
                            uint256 votingPeriod) external returns (uint256) {
        require(votingWeight[msg.sender] > 0, "no voting weight");
        require(votingPeriod > 0, "zero period");
        proposals.push(Proposal({
            proposer: msg.sender, title: title,
            descriptionHash: descriptionHash, votesFor: 0, votesAgainst: 0,
            deadline: block.timestamp + votingPeriod, executed: false
        }));
        uint256 id = proposals.length - 1;
        emit ProposalCreated(id, msg.sender, title);
        return id;
    }

    function vote(uint256 id, bool support) external {
        require(id < proposals.length, "no proposal");
        Proposal storage p = proposals[id];
        require(block.timestamp <= p.deadline, "voting closed");
        require(!hasVoted[id][msg.sender], "already voted");
        uint256 weight = votingWeight[msg.sender];
        require(weight > 0, "no voting weight");
        hasVoted[id][msg.sender] = true;
        if (support) p.votesFor += weight; else p.votesAgainst += weight;
        emit Voted(id, msg.sender, support, weight);
    }

    /// @notice Marks a proposal executed and reports pass/fail. Performs no
    ///         external calls; enactment happens off-chain / by other contracts.
    function execute(uint256 id) external returns (bool passed) {
        require(id < proposals.length, "no proposal");
        Proposal storage p = proposals[id];
        require(block.timestamp > p.deadline, "voting open");
        require(!p.executed, "already executed");
        p.executed = true;
        passed = p.votesFor > p.votesAgainst
              && (p.votesFor + p.votesAgainst) >= quorum;
        emit ProposalExecuted(id, passed);
    }

    function proposalCount() external view returns (uint256) {
        return proposals.length;
    }
}
