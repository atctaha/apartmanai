class DashboardStats {
  final double totalDuesExpected;
  final double collectedDues;
  final double unpaidDues;
  final int openRequests;
  final double totalExpenses;
  final double netBalance;

  DashboardStats({
    required this.totalDuesExpected,
    required this.collectedDues,
    required this.unpaidDues,
    required this.openRequests,
    required this.totalExpenses,
    required this.netBalance,
  });

  factory DashboardStats.fromJson(Map<String, dynamic> json) {
    return DashboardStats(
      totalDuesExpected: (json['total_dues_expected'] ?? 0).toDouble(),
      collectedDues: (json['collected_dues'] ?? 0).toDouble(),
      unpaidDues: (json['unpaid_dues'] ?? 0).toDouble(),
      openRequests: json['open_requests'] ?? 0,
      totalExpenses: (json['total_expenses'] ?? 0).toDouble(),
      netBalance: (json['net_balance'] ?? 0).toDouble(),
    );
  }

  double get collectionRate {
    if (totalDuesExpected == 0) return 0;
    return (collectedDues / totalDuesExpected) * 100;
  }
}
