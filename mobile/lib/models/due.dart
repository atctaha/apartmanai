class Due {
  final int id;
  final int userId;
  final double amount;
  final String month;
  final bool isPaid;
  final String createdAt;
  final String? residentName;
  final String? apartmentNumber;

  Due({
    required this.id,
    required this.userId,
    required this.amount,
    required this.month,
    required this.isPaid,
    required this.createdAt,
    this.residentName,
    this.apartmentNumber,
  });

  factory Due.fromJson(Map<String, dynamic> json) {
    return Due(
      id: json['id'],
      userId: json['user_id'],
      amount: (json['amount'] as num).toDouble(),
      month: json['month'],
      isPaid: json['is_paid'] ?? false,
      createdAt: json['created_at'],
      residentName: json['resident_name'],
      apartmentNumber: json['apartment_number'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'user_id': userId,
      'amount': amount,
      'month': month,
      'is_paid': isPaid,
      'created_at': createdAt,
      'resident_name': residentName,
      'apartment_number': apartmentNumber,
    };
  }
}
