class Invoice {
  final int id;
  final String title;
  final double amount;
  final String date;
  final String? aiAnalysis;
  final String createdAt;

  Invoice({
    required this.id,
    required this.title,
    required this.amount,
    required this.date,
    this.aiAnalysis,
    required this.createdAt,
  });

  factory Invoice.fromJson(Map<String, dynamic> json) {
    return Invoice(
      id: json['id'],
      title: json['title'],
      amount: (json['amount'] as num).toDouble(),
      date: json['date'],
      aiAnalysis: json['ai_analysis'],
      createdAt: json['created_at'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'amount': amount,
      'date': date,
      'ai_analysis': aiAnalysis,
      'created_at': createdAt,
    };
  }
}
