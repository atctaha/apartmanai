import 'package:flutter/material.dart';
import 'dart:convert';
import '../utils/colors.dart';
import '../services/auth_service.dart';
import '../services/api_service.dart';
import 'login_screen.dart';
import 'admin/announcements_screen.dart';
import 'admin/requests_screen.dart';
import 'admin/residents_screen.dart';
import 'admin/finance_screen.dart';
import 'admin/ai_invoice_screen.dart';
import 'admin/polls_screen.dart';

class AdminDashboard extends StatefulWidget {
  const AdminDashboard({Key? key}) : super(key: key);

  @override
  State<AdminDashboard> createState() => _AdminDashboardState();
}

class _AdminDashboardState extends State<AdminDashboard> {
  final _authService = AuthService();
  final _apiService = ApiService();

  Map<String, dynamic>? user;
  bool isLoading = true;
  double totalBalance = 0;
  double collectionRate = 0;
  int openRequests = 0;
  double unpaidDues = 0;

  @override
  void initState() {
    super.initState();
    _loadUserAndStats();
  }

  Future<void> _loadUserAndStats() async {
    final currentUser = await _authService.getUser();
    if (currentUser != null) {
      setState(() {
        user = currentUser.toJson();
      });
    }
    await _fetchDashboardStats();
  }

  Future<void> _fetchDashboardStats() async {
    try {
      final stats = await _apiService.getAdminDashboard();
      setState(() {
        totalBalance = stats.netBalance;
        collectionRate = stats.collectionRate;
        openRequests = stats.openRequests;
        unpaidDues = stats.unpaidDues;
        isLoading = false;
      });
    } catch(e) {
      setState(() => isLoading = false);
      debugPrint("Error fetching admin stats: $e");
    }
  }

  void _logout() async {
    await _authService.logout();
    if (!mounted) return;
    Navigator.pushAndRemoveUntil(
      context,
      MaterialPageRoute(builder: (_) => const LoginScreen()),
      (r) => false
    );
  }

  @override
  Widget build(BuildContext context) {
    // Info
    final name = user?['name'] ?? 'Yönetici';
    final initial = name.isNotEmpty ? name.substring(0, 1).toUpperCase() : 'Y';

    return Scaffold(
      backgroundColor: AppColors.background,
      appBar: AppBar(
        title: const Text('Dashboard', style: TextStyle(fontWeight: FontWeight.bold)),
        actions: [
          PopupMenuButton<String>(
            icon: const Icon(Icons.menu),
            onSelected: (value) {
              switch (value) {
                case 'announcements':
                  Navigator.push(context, MaterialPageRoute(builder: (_) => const AdminAnnouncementsScreen()));
                  break;
                case 'requests':
                  Navigator.push(context, MaterialPageRoute(builder: (_) => const AdminRequestsScreen()));
                  break;
                case 'residents':
                  Navigator.push(context, MaterialPageRoute(builder: (_) => const AdminResidentsScreen()));
                  break;
                case 'finance':
                  Navigator.push(context, MaterialPageRoute(builder: (_) => const AdminFinanceScreen()));
                  break;
                case 'ai_invoice':
                  Navigator.push(context, MaterialPageRoute(builder: (_) => const AdminAIInvoiceScreen()));
                  break;
                case 'polls':
                  Navigator.push(context, MaterialPageRoute(builder: (_) => const AdminPollsScreen()));
                  break;
                case 'logout':
                  _logout();
                  break;
              }
            },
            itemBuilder: (context) => [
              const PopupMenuItem(value: 'announcements', child: Row(children: [Icon(Icons.campaign), SizedBox(width: 8), Text('Duyurular')])),
              const PopupMenuItem(value: 'requests', child: Row(children: [Icon(Icons.message), SizedBox(width: 8), Text('Talep Yönetimi')])),
              const PopupMenuItem(value: 'residents', child: Row(children: [Icon(Icons.group), SizedBox(width: 8), Text('Sakinler')])),
              const PopupMenuItem(value: 'finance', child: Row(children: [Icon(Icons.account_balance), SizedBox(width: 8), Text('Aidat & Finans')])),
              const PopupMenuItem(value: 'ai_invoice', child: Row(children: [Icon(Icons.document_scanner), SizedBox(width: 8), Text('AI Fatura Analizi')])),
              const PopupMenuItem(value: 'polls', child: Row(children: [Icon(Icons.bar_chart), SizedBox(width: 8), Text('Anket Yönetimi')])),
              const PopupMenuItem(value: 'logout', child: Row(children: [Icon(Icons.logout, color: AppColors.danger), SizedBox(width: 8), Text('Çıkış Yap')])),
            ],
          ),
        ],
      ),
      body: isLoading 
        ? const Center(child: CircularProgressIndicator(color: AppColors.primary))
        : SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // User greeting
            Row(
              children: [
                CircleAvatar(
                  backgroundColor: AppColors.primary,
                  radius: 24,
                  child: Text(
                    initial,
                    style: const TextStyle(color: Colors.white, fontSize: 20, fontWeight: FontWeight.bold),
                  ),
                ),
                const SizedBox(width: 16),
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      name,
                      style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: AppColors.textDark),
                    ),
                    const Text(
                      'Yeşilyurt Sitesi Yönetimi',
                      style: TextStyle(fontSize: 14, color: AppColors.textLight),
                    ),
                  ],
                )
              ],
            ),
            const SizedBox(height: 32),

            // Toplam Kasa & Tahsilat
            Row(
              children: [
                Expanded(
                  child: _buildStatCard('TOPLAM KASA', '₺${totalBalance.toStringAsFixed(0)}', Icons.account_balance_wallet, Colors.green),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: _buildStatCard('TAHSİLAT ORANI', '%${collectionRate.toStringAsFixed(0)}', Icons.trending_up, Colors.blue),
                ),
              ],
            ),
            const SizedBox(height: 16),
            Row(
              children: [
                Expanded(
                  child: _buildStatCard('AÇIK TALEPLER', '$openRequests', Icons.warning_amber_rounded, Colors.orange),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: _buildStatCard('ÖDENMEMİŞ AİDAT', '₺${unpaidDues.toStringAsFixed(0)}', Icons.credit_card_off, AppColors.danger),
                ),
              ],
            ),

            const SizedBox(height: 32),
            const Text('Hızlı İşlemler', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: AppColors.textDark)),
            const SizedBox(height: 16),
            
            // Quick action menu
            _buildActionItem(Icons.group, 'Sakin Listesi', 'Site sakinlerini görüntüle ve ekle', () {
              Navigator.push(context, MaterialPageRoute(builder: (_) => const AdminResidentsScreen()));
            }),
            const SizedBox(height: 12),
            _buildActionItem(Icons.message, 'Talep Yönetimi', '$openRequests bekleyen talep', () {
              Navigator.push(context, MaterialPageRoute(builder: (_) => const AdminRequestsScreen()));
            }),
            const SizedBox(height: 12),
            _buildActionItem(Icons.document_scanner, 'AI Fatura Analizi', 'Fatura yükle ve analiz et', () {
              Navigator.push(context, MaterialPageRoute(builder: (_) => const AdminAIInvoiceScreen()));
            }),
            const SizedBox(height: 12),
            _buildActionItem(Icons.bar_chart, 'Anket Yönetimi', 'Sakinler için anket oluştur', () {
              Navigator.push(context, MaterialPageRoute(builder: (_) => const AdminPollsScreen()));
            }),

          ],
        ),
      ),
    );
  }

  Widget _buildStatCard(String title, String value, IconData icon, Color color) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: Colors.grey.shade100),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(
              color: color.withOpacity(0.1),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Icon(icon, color: color, size: 24),
          ),
          const SizedBox(height: 16),
          Text(title, style: const TextStyle(fontSize: 11, fontWeight: FontWeight.bold, color: AppColors.textLight)),
          const SizedBox(height: 4),
          Text(value, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w900, color: AppColors.textDark)),
        ],
      ),
    );
  }

  Widget _buildActionItem(IconData icon, String title, String subtitle, VoidCallback onTap) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(16),
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: Colors.grey.shade100),
        ),
        child: Row(
          children: [
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: AppColors.background,
                borderRadius: BorderRadius.circular(12),
              ),
              child: Icon(icon, color: AppColors.primary),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(title, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: AppColors.textDark)),
                  const SizedBox(height: 2),
                  Text(subtitle, style: const TextStyle(fontSize: 13, color: AppColors.textLight)),
                ],
              ),
            ),
            const Icon(Icons.chevron_right, color: AppColors.textLight),
          ],
        ),
      ),
    );
  }
}
