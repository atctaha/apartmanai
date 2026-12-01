class Poll {
  final int id;
  final String title;
  final String? description;
  final DateTime endDate;
  final bool isActive;
  final DateTime createdAt;
  final int totalVotes;
  final List<PollOption> options;
  final bool? hasVoted;
  final int? userVoteOptionId;

  Poll({
    required this.id,
    required this.title,
    this.description,
    required this.endDate,
    required this.isActive,
    required this.createdAt,
    required this.totalVotes,
    required this.options,
    this.hasVoted,
    this.userVoteOptionId,
  });

  factory Poll.fromJson(Map<String, dynamic> json) {
    return Poll(
      id: json['id'],
      title: json['title'],
      description: json['description'],
      endDate: DateTime.parse(json['end_date']),
      isActive: json['is_active'],
      createdAt: DateTime.parse(json['created_at']),
      totalVotes: json['total_votes'] ?? 0,
      options: (json['options'] as List)
          .map((opt) => PollOption.fromJson(opt))
          .toList(),
      hasVoted: json['has_voted'],
      userVoteOptionId: json['user_vote_option_id'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'description': description,
      'end_date': endDate.toIso8601String(),
      'is_active': isActive,
      'created_at': createdAt.toIso8601String(),
      'total_votes': totalVotes,
      'options': options.map((opt) => opt.toJson()).toList(),
      'has_voted': hasVoted,
      'user_vote_option_id': userVoteOptionId,
    };
  }

  String get remainingTimeText {
    final now = DateTime.now();
    final diff = endDate.difference(now);

    if (diff.isNegative) return 'Süresi dolmuş';

    final days = diff.inDays;
    final hours = diff.inHours % 24;

    if (days > 0) return '$days gün $hours saat kaldı';
    if (hours > 0) return '$hours saat kaldı';
    return 'Az süre kaldı';
  }
}

class PollOption {
  final int id;
  final int pollId;
  final String optionText;
  final int voteCount;

  PollOption({
    required this.id,
    required this.pollId,
    required this.optionText,
    required this.voteCount,
  });

  factory PollOption.fromJson(Map<String, dynamic> json) {
    return PollOption(
      id: json['id'],
      pollId: json['poll_id'],
      optionText: json['option_text'],
      voteCount: json['vote_count'] ?? 0,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'poll_id': pollId,
      'option_text': optionText,
      'vote_count': voteCount,
    };
  }
}

class PollVoter {
  final String userName;
  final String apartmentNumber;
  final String optionText;

  PollVoter({
    required this.userName,
    required this.apartmentNumber,
    required this.optionText,
  });

  factory PollVoter.fromJson(Map<String, dynamic> json) {
    return PollVoter(
      userName: json['user_name'],
      apartmentNumber: json['apartment_number'],
      optionText: json['option_text'],
    );
  }
}

class PollDetails extends Poll {
  final List<PollVoter> voters;

  PollDetails({
    required super.id,
    required super.title,
    super.description,
    required super.endDate,
    required super.isActive,
    required super.createdAt,
    required super.totalVotes,
    required super.options,
    super.hasVoted,
    super.userVoteOptionId,
    required this.voters,
  });

  factory PollDetails.fromJson(Map<String, dynamic> json) {
    return PollDetails(
      id: json['id'],
      title: json['title'],
      description: json['description'],
      endDate: DateTime.parse(json['end_date']),
      isActive: json['is_active'],
      createdAt: DateTime.parse(json['created_at']),
      totalVotes: json['total_votes'] ?? 0,
      options: (json['options'] as List)
          .map((opt) => PollOption.fromJson(opt))
          .toList(),
      hasVoted: json['has_voted'],
      userVoteOptionId: json['user_vote_option_id'],
      voters: (json['voters'] as List?)
              ?.map((voter) => PollVoter.fromJson(voter))
              .toList() ??
          [],
    );
  }
}
