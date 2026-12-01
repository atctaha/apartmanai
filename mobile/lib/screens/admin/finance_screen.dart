import 'package:flutter/material.dart';
import '../../utils/colors.dart';
import '../../services/api_service.dart';
import '../../models/due.dart';
import '../../models/invoice.dart';
import '../../models/user.dart';
import 'ai_invoice_screen.dart';

class AdminFinanceScreen extends StatefulWidget {
  final bool embedded;
  const AdminFinanceScreen({Key? key, this.embedded = false}) : super(key: key);

  @override
  State<AdminFinanceScreen> createState() => _AdminFinanceScreenState();
}

class _AdminFinanceScreenState extends State<AdminFinanceScreen> with SingleTickerProviderStateMixin {
  final _apiService = ApiService();
  late TabController _tabController;

  List<Due> dues = [];
  List<Invoice> invoices = [];
  List<User> residents = [];
  bool isLoadingDues = true;
  bool isLoadingInvoices = true;

  double get totalCollected => dues.where((d) => d.isPaid).fold(0, (sum, d) => sum + d.amount);
  double get totalExpenses => invoices.fold(0, (sum, i) => sum + i.amount);
  double get netBalance => totalCollected - totalExpenses;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 3, vsync: this);
    _loadData();
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  Future<void> _loadData() async {
    await Future.wait([_loadDues(), _loadInvoices(), _loadResidents()]);
  }

  Future<void> _loadDues() async {
    try {
      final data = await _apiService.getAdminDues();
      setState(() {
        dues = data;
        isLoadingDues = false;
      });
    } catch (e) {
      setState(() => isLoadingDues = false);
    }
  }

  Future<void> _loadInvoices() async {
    try {
      final data = await _apiService.getInvoices();
      setState(() {
        invoices = data;
        isLoadingInvoices = false;
      });
    } catch (e) {
      setState(() => isLoadingInvoices = false);
    }
  }

  Future<void> _loadResidents() async {
    try {
      final data = await _apiService.getResidents();
      setState(() => residents = data);
    } catch (e) {
      debugPrint('Error loading residents: $e');
    }
  }

  void _showAssignDueDialog() {
    int? selectedUserId;
    final amountController = TextEditingController();
    final monthController = TextEditingController();

    showDialog(
      context: context,
      builder: (context) => StatefulBuilder(
        builder: (context, setDialogState) => AlertDialog(
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
          title: Text(
            'Aidat Ata',
            style: TextStyle(
              color: Colors.green.shade700,
              fontWeight: FontWeight.bold,
              fontSize: 20,
            ),
          ),
          content: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                DropdownButtonFormField<int>(
                  value: selectedUserId,
                  decoration: InputDecoration(
                    labelText: 'Sakin Seç',
                    labelStyle: TextStyle(color: Colors.green.shade700),
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                    focusedBorder: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                      borderSide: BorderSide(color: Colors.green.shade700, width: 2),
                    ),
                  ),
                  items: residents.map((r) => DropdownMenuItem(
                    value: r.id,
                    child: Text('${r.name} - ${r.apartmentNumber}'),
                  )).toList(),
                  onChanged: (value) => setDialogState(() => selectedUserId = value),
                ),
                const SizedBox(height: 12),
                TextField(
                  controller: amountController,
                  decoration: InputDecoration(
                    labelText: 'Tutar (₺)',
                    labelStyle: TextStyle(color: Colors.green.shade700),
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                    focusedBorder: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                      borderSide: BorderSide(color: Colors.green.shade700, width: 2),
                    ),
                  ),
                  keyboardType: TextInputType.number,
                ),
                const SizedBox(height: 12),
                TextField(
                  controller: monthController,
                  decoration: InputDecoration(
                    labelText: 'Ay (örn: Mart 2025)',
                    labelStyle: TextStyle(color: Colors.green.shade700),
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                    focusedBorder: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                      borderSide: BorderSide(color: Colors.green.shade700, width: 2),
                    ),
                  ),
                ),
              ],
            ),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context),
              style: TextButton.styleFrom(
                foregroundColor: Colors.grey.shade600,
              ),
              child: const Text('İptal'),
            ),
            ElevatedButton(
              onPressed: () async {
                if (selectedUserId == null || amountController.text.isEmpty || monthController.text.isEmpty) {
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(content: Text('Lütfen tüm alanları doldurun')),
                  );
                  return;
                }
                try {
                  await _apiService.assignDue(selectedUserId!, double.parse(amountController.text), monthController.text);
                  if (!mounted) return;
                  Navigator.pop(context);
                  _loadDues();
                  ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Aidat atandı')));
                } catch (e) {
                  if (!mounted) return;
                  ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Hata: $e')));
                }
              },
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.green.shade700,
                foregroundColor: Colors.white,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
                padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
              ),
              child: const Text('Ata'),
            ),
          ],
        ),
      ),
    );
  }

  void _showAddInvoiceDialog() {
    final titleController = TextEditingController();
    final amountController = TextEditingController();
    final dateController = TextEditingController();

    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        title: Text(
          'Manuel Gider Ekle',
          style: TextStyle(
            color: Colors.green.shade700,
            fontWeight: FontWeight.bold,
            fontSize: 20,
          ),
        ),
        content: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(
                controller: titleController,
                decoration: InputDecoration(
                  labelText: 'Gider Türü',
                  labelStyle: TextStyle(color: Colors.green.shade700),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                  focusedBorder: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                    borderSide: BorderSide(color: Colors.green.shade700, width: 2),
                  ),
                ),
              ),
              const SizedBox(height: 12),
              TextField(
                controller: amountController,
                decoration: InputDecoration(
                  labelText: 'Tutar (₺)',
                  labelStyle: TextStyle(color: Colors.green.shade700),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                  focusedBorder: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                    borderSide: BorderSide(color: Colors.green.shade700, width: 2),
                  ),
                ),
                keyboardType: TextInputType.number,
              ),
              const SizedBox(height: 12),
              TextField(
                controller: dateController,
                decoration: InputDecoration(
                  labelText: 'Tarih/Dönem',
                  labelStyle: TextStyle(color: Colors.green.shade700),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                  focusedBorder: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                    borderSide: BorderSide(color: Colors.green.shade700, width: 2),
                  ),
                ),
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            style: TextButton.styleFrom(
              foregroundColor: Colors.grey.shade600,
            ),
            child: const Text('İptal'),
          ),
          ElevatedButton(
            onPressed: () async {
              if (titleController.text.isEmpty || amountController.text.isEmpty || dateController.text.isEmpty) {
                ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Lütfen tüm alanları doldurun')));
                return;
              }
              try {
                await _apiService.addInvoice(titleController.text, double.parse(amountController.text), dateController.text);
                if (!mounted) return;
                Navigator.pop(context);
                _loadInvoices();
                ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Gider eklendi')));
              } catch (e) {
                if (!mounted) return;
                ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Hata: $e')));
              }
            },
            style: ElevatedButton.styleFrom(
              backgroundColor: Colors.green.shade700,
              foregroundColor: Colors.white,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12),
              ),
              padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
            ),
            child: const Text('Ekle'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.background,
      body: Column(
        children: [
          // Green gradient header
          Container(
            width: double.infinity,
            decoration: BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [Colors.green.shade700, Colors.green.shade500],
              ),
            ),
            child: SafeArea(
              bottom: false,
              child: Column(
                children: [
                  Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 20),
                    child: const Text(
                      'Finans & Aidat',
                      style: TextStyle(
                        fontSize: 24,
                        fontWeight: FontWeight.bold,
                        color: Colors.white,
                      ),
                      textAlign: TextAlign.center,
                    ),
                  ),
                  TabBar(
                    controller: _tabController,
                    indicatorColor: Colors.white,
                    labelColor: Colors.white,
                    unselectedLabelColor: Colors.white70,
                    tabs: const [
                      Tab(text: 'Aidatlar'),
                      Tab(text: 'Giderler'),
                      Tab(text: 'AI Fatura'),
                    ],
                  ),
                ],
              ),
            ),
          ),
          // Summary Cards
          Container(
            color: Colors.white,
            padding: const EdgeInsets.all(16),
            child: Row(
              children: [
                Expanded(child: _buildSummaryCard('Tahsilat', '₺${totalCollected.toStringAsFixed(0)}', Colors.green.shade700)),
                const SizedBox(width: 12),
                Expanded(child: _buildSummaryCard('Gider', '₺${totalExpenses.toStringAsFixed(0)}', Colors.red.shade700)),
                const SizedBox(width: 12),
                Expanded(child: _buildSummaryCard('Net', '₺${netBalance.toStringAsFixed(0)}', Colors.green.shade600)),
              ],
            ),
          ),
          Expanded(
            child: TabBarView(
              controller: _tabController,
              children: [
                _buildDuesTab(),
                _buildInvoicesTab(),
                const AdminAIInvoiceScreen(embedded: true),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildSummaryCard(String title, String value, Color color) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        children: [
          Text(title, style: TextStyle(fontSize: 11, color: color, fontWeight: FontWeight.bold)),
          const SizedBox(height: 4),
          Text(value, style: TextStyle(fontSize: 16, fontWeight: FontWeight.w900, color: color)),
        ],
      ),
    );
  }

  Widget _buildDuesTab() {
    if (isLoadingDues) return const Center(child: CircularProgressIndicator(color: AppColors.primary));

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.all(16),
          child: ElevatedButton.icon(
            onPressed: _showAssignDueDialog,
            icon: const Icon(Icons.add),
            label: const Text('Aidat Ata'),
            style: ElevatedButton.styleFrom(minimumSize: const Size(double.infinity, 48)),
          ),
        ),
        Expanded(
          child: RefreshIndicator(
            onRefresh: _loadDues,
            child: dues.isEmpty
                ? const Center(child: Text('Henüz aidat yok'))
                : ListView.builder(
                    padding: const EdgeInsets.symmetric(horizontal: 16),
                    itemCount: dues.length,
                    itemBuilder: (context, index) {
                      final due = dues[index];
                      return Card(
                        margin: const EdgeInsets.only(bottom: 8),
                        child: ListTile(
                          title: Text('${due.residentName} - ${due.apartmentNumber}'),
                          subtitle: Text(due.month),
                          trailing: Column(
                            mainAxisAlignment: MainAxisAlignment.center,
                            crossAxisAlignment: CrossAxisAlignment.end,
                            children: [
                              Text('₺${due.amount.toStringAsFixed(0)}', style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                              Text(due.isPaid ? 'Ödendi' : 'Bekliyor', style: TextStyle(fontSize: 12, color: due.isPaid ? Colors.green : Colors.orange)),
                            ],
                          ),
                          onTap: due.isPaid ? null : () async {
                            try {
                              await _apiService.markDueAsPaid(due.id);
                              _loadDues();
                              if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Aidat ödendi olarak işaretlendi')));
                            } catch (e) {
                              if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Hata: $e')));
                            }
                          },
                        ),
                      );
                    },
                  ),
          ),
        ),
      ],
    );
  }

  Widget _buildInvoicesTab() {
    if (isLoadingInvoices) return const Center(child: CircularProgressIndicator(color: AppColors.primary));

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.all(16),
          child: ElevatedButton.icon(
            onPressed: _showAddInvoiceDialog,
            icon: const Icon(Icons.add),
            label: const Text('Manuel Gider Ekle'),
            style: ElevatedButton.styleFrom(minimumSize: const Size(double.infinity, 48)),
          ),
        ),
        Expanded(
          child: RefreshIndicator(
            onRefresh: _loadInvoices,
            child: invoices.isEmpty
                ? const Center(child: Text('Henüz gider yok'))
                : ListView.builder(
                    padding: const EdgeInsets.symmetric(horizontal: 16),
                    itemCount: invoices.length,
                    itemBuilder: (context, index) {
                      final invoice = invoices[index];
                      return Card(
                        margin: const EdgeInsets.only(bottom: 8),
                        child: ExpansionTile(
                          title: Text(invoice.title),
                          subtitle: Text(invoice.date),
                          trailing: Text('₺${invoice.amount.toStringAsFixed(0)}', style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: Colors.red)),
                          children: invoice.aiAnalysis != null ? [
                            Padding(
                              padding: const EdgeInsets.all(16),
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  const Text('AI Analizi:', style: TextStyle(fontWeight: FontWeight.bold)),
                                  const SizedBox(height: 8),
                                  Text(invoice.aiAnalysis!, style: const TextStyle(fontSize: 13)),
                                ],
                              ),
                            ),
                          ] : [],
                        ),
                      );
                    },
                  ),
          ),
        ),
      ],
    );
  }
}
