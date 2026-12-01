import 'dart:io';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import '../../utils/colors.dart';
import '../../services/api_service.dart';

class AdminAIInvoiceScreen extends StatefulWidget {
  final bool embedded;
  const AdminAIInvoiceScreen({Key? key, this.embedded = false}) : super(key: key);

  @override
  State<AdminAIInvoiceScreen> createState() => _AdminAIInvoiceScreenState();
}

class _AdminAIInvoiceScreenState extends State<AdminAIInvoiceScreen> {
  final _apiService = ApiService();
  final _picker = ImagePicker();

  File? _selectedImage;
  bool _isAnalyzing = false;
  Map<String, dynamic>? _analysisResult;

  Future<void> _pickImage() async {
    final pickedFile = await _picker.pickImage(source: ImageSource.gallery);
    if (pickedFile != null) {
      setState(() {
        _selectedImage = File(pickedFile.path);
        _analysisResult = null;
      });
    }
  }

  Future<void> _analyzeInvoice() async {
    if (_selectedImage == null) return;

    setState(() {
      _isAnalyzing = true;
      _analysisResult = null;
    });

    try {
      final result = await _apiService.analyzeInvoice(_selectedImage!.path);
      setState(() {
        _analysisResult = result;
        _isAnalyzing = false;
      });
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Fatura başarıyla analiz edildi ve sisteme kaydedildi!')),
        );
      }
    } catch (e) {
      setState(() => _isAnalyzing = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Analiz hatası: $e')),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final content = SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // Image Upload Card
          GestureDetector(
            onTap: _pickImage,
            child: Container(
              height: 200,
              decoration: BoxDecoration(
                color: Colors.white,
                borderRadius: BorderRadius.circular(16),
                border: Border.all(color: Colors.grey.shade300, width: 2, style: BorderStyle.solid),
              ),
              child: _selectedImage == null
                  ? Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Icon(Icons.cloud_upload, size: 64, color: Colors.grey.shade400),
                        const SizedBox(height: 16),
                        Text(
                          'Fatura Fotoğrafı Yükle',
                          style: TextStyle(fontSize: 16, color: Colors.grey.shade600),
                        ),
                      ],
                    )
                  : ClipRRect(
                      borderRadius: BorderRadius.circular(14),
                      child: Image.file(_selectedImage!, fit: BoxFit.cover),
                    ),
            ),
          ),
          const SizedBox(height: 20),

          // Analyze Button
          if (_selectedImage != null)
            ElevatedButton.icon(
              onPressed: _isAnalyzing ? null : _analyzeInvoice,
              icon: _isAnalyzing
                  ? const SizedBox(
                      width: 20,
                      height: 20,
                      child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2),
                    )
                  : const Icon(Icons.auto_awesome),
              label: Text(_isAnalyzing ? 'Analiz Ediliyor...' : 'Yapay Zeka ile Analiz Et'),
              style: ElevatedButton.styleFrom(
                padding: const EdgeInsets.symmetric(vertical: 16),
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
              ),
            ),

          // Analysis Results
          if (_analysisResult != null) ...[
            const SizedBox(height: 24),
            const Text('Analiz Sonuçları', style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
            const SizedBox(height: 16),
            _buildResultCard(
              'Gider Türü',
              _analysisResult!['ai_result']?['title'] ?? 'N/A',
              Icons.description,
            ),
            const SizedBox(height: 12),
            _buildResultCard(
              'Tutar',
              '₺${_analysisResult!['ai_result']?['amount']?.toString() ?? '0'}',
              Icons.attach_money,
            ),
            const SizedBox(height: 12),
            _buildResultCard(
              'Dönem/Tarih',
              _analysisResult!['ai_result']?['date'] ?? 'N/A',
              Icons.calendar_today,
            ),
            const SizedBox(height: 20),
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: Colors.green.shade50,
                borderRadius: BorderRadius.circular(12),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Icon(Icons.analytics, color: Colors.green.shade700),
                      const SizedBox(width: 8),
                      Text('AI Analiz Raporu', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: Colors.green.shade700)),
                    ],
                  ),
                  const SizedBox(height: 12),
                  Text(
                    _analysisResult!['ai_result']?['analysis'] ?? 'Analiz mevcut değil',
                    style: const TextStyle(fontSize: 14),
                  ),
                ],
              ),
            ),
            if (_analysisResult!['ai_result']?['anomaly_detected'] == true) ...[
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Colors.orange.shade50,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: Colors.orange, width: 2),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Row(
                      children: [
                        Icon(Icons.warning_amber, color: Colors.orange),
                        SizedBox(width: 8),
                        Text('Anomali Tespit Edildi', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: Colors.orange)),
                      ],
                    ),
                    const SizedBox(height: 8),
                    Text(
                      _analysisResult!['ai_result']?['anomaly_message'] ?? '',
                      style: const TextStyle(fontSize: 14, color: Colors.orange),
                    ),
                  ],
                ),
              ),
            ],
          ],
        ],
      ),
    );

    if (widget.embedded) {
      return Scaffold(
        backgroundColor: AppColors.background,
        body: content,
      );
    }

    return Scaffold(
      backgroundColor: AppColors.background,
      body: Column(
        children: [
          // Green Gradient Header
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
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 20),
                child: const Text(
                  'AI Fatura Analizi',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    color: Colors.white,
                    fontSize: 24,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
            ),
          ),
          // Body Content
          Expanded(child: content),
        ],
      ),
    );
  }

  Widget _buildResultCard(String label, String value, IconData icon) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(
              color: Colors.green.shade100,
              borderRadius: BorderRadius.circular(10),
            ),
            child: Icon(icon, color: Colors.green.shade700),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(label, style: TextStyle(fontSize: 12, color: Colors.grey.shade600)),
                const SizedBox(height: 4),
                Text(value, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
