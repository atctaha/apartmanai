import 'package:flutter/material.dart';
import '../../utils/colors.dart';
import 'requests_screen.dart';
import 'announcements_screen.dart';

class AdminCommunicationLayout extends StatefulWidget {
  const AdminCommunicationLayout({Key? key}) : super(key: key);

  @override
  State<AdminCommunicationLayout> createState() => _AdminCommunicationLayoutState();
}

class _AdminCommunicationLayoutState extends State<AdminCommunicationLayout> with SingleTickerProviderStateMixin {
  late TabController _tabController;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 2, vsync: this);
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.background,
      body: Column(
        children: [
          // Green gradient header with tabs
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
                      'İletişim',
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
                      Tab(text: 'Talepler'),
                      Tab(text: 'Duyurular'),
                    ],
                  ),
                ],
              ),
            ),
          ),
          // Tab content
          Expanded(
            child: TabBarView(
              controller: _tabController,
              children: const [
                AdminRequestsScreen(embedded: true),
                AdminAnnouncementsScreen(embedded: true),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
