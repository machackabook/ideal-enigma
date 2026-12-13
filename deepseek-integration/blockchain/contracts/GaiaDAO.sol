// SPDX-License-Identifier: MIT
// Copyright: The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274 / © 2026 The Architect / Cryptic News LLC. All Rights Reserved.
pragma solidity ^0.8.20;

/// @title GaiaDAO
/// @notice Membership DAO with internal treasury accounting. Members join by
///         owner invitation, vote on spending proposals, and approved
///         amounts are recorded as claimable balances (pull pattern).
///         Fresh source; not deployed. Holds no embedded keys/addresses.
contract GaiaDAO {
    struct SpendProposal {
        address beneficiary;
        uint256 amount;
        string memoHash;
        uint256 approvals;
        uint256 deadline;
        bool executed;
    }

    address public owner;
    uint256 public memberCount;
    uint256 public approvalThreshold;
    mapping(address => bool) public isMember;
    mapping(address => uint256) public claimable;
    SpendProposal[] public spendProposals;
    mapping(uint256 => mapping(address => bool)) public hasApproved;

    event MemberAdded(address indexed member);
    event MemberRemoved(address indexed member);
    event SpendProposed(uint256 indexed id, address indexed beneficiary, uint256 amount);
    event SpendApproved(uint256 indexed id, address indexed member);
    event SpendExecuted(uint256 indexed id, address indexed beneficiary, uint256 amount);
    event Claimed(address indexed member, uint256 amount);
    event Funded(address indexed from, uint256 amount);

    modifier onlyOwner() {
        require(msg.sender == owner, "not owner");
        _;
    }
    modifier onlyMember() {
        require(isMember[msg.sender], "not member");
        _;
    }

    constructor(uint256 approvalThreshold_) {
        require(approvalThreshold_ > 0, "zero threshold");
        owner = msg.sender;
        approvalThreshold = approvalThreshold_;
        isMember[msg.sender] = true;
        memberCount = 1;
    }

    receive() external payable {
        emit Funded(msg.sender, msg.value);
    }

    function addMember(address member) external onlyOwner {
        require(member != address(0) && !isMember[member], "bad member");
        isMember[member] = true;
        memberCount += 1;
        emit MemberAdded(member);
    }

    function removeMember(address member) external onlyOwner {
        require(isMember[member] && member != owner, "bad member");
        isMember[member] = false;
        memberCount -= 1;
        emit MemberRemoved(member);
    }

    function proposeSpend(address beneficiary, uint256 amount,
                          string calldata memoHash, uint256 votingPeriod)
        external onlyMember returns (uint256)
    {
        require(beneficiary != address(0) && amount > 0 && votingPeriod > 0, "bad proposal");
        spendProposals.push(SpendProposal({
            beneficiary: beneficiary, amount: amount, memoHash: memoHash,
            approvals: 0, deadline: block.timestamp + votingPeriod, executed: false
        }));
        uint256 id = spendProposals.length - 1;
        emit SpendProposed(id, beneficiary, amount);
        return id;
    }

    function approveSpend(uint256 id) external onlyMember {
        require(id < spendProposals.length, "no proposal");
        SpendProposal storage p = spendProposals[id];
        require(block.timestamp <= p.deadline, "voting closed");
        require(!hasApproved[id][msg.sender], "already approved");
        hasApproved[id][msg.sender] = true;
        p.approvals += 1;
        emit SpendApproved(id, msg.sender);
    }

    function executeSpend(uint256 id) external onlyMember {
        require(id < spendProposals.length, "no proposal");
        SpendProposal storage p = spendProposals[id];
        require(!p.executed, "already executed");
        require(p.approvals >= approvalThreshold, "threshold not met");
        require(address(this).balance >= p.amount, "insufficient treasury");
        p.executed = true;
        claimable[p.beneficiary] += p.amount;
        emit SpendExecuted(id, p.beneficiary, p.amount);
    }

    function claim() external {
        uint256 amount = claimable[msg.sender];
        require(amount > 0, "nothing claimable");
        claimable[msg.sender] = 0;
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "transfer failed");
        emit Claimed(msg.sender, amount);
    }
}
