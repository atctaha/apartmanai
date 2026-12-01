import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/user.dart';
import '../models/due.dart';
import '../models/invoice.dart';
import '../models/request.dart';
import '../models/announcement.dart';
import '../models/dashboard_stats.dart';
import '../models/visitor_code.dart';
import '../models/poll.dart';

class ApiService {
  // Base URL - Use Mac's IP for real device, localhost for simulator
  static const String baseUrl = 'http://localhost:5001/api';

  // Singleton pattern
  static final ApiService _instance = ApiService._internal();
  factory ApiService() => _instance;
  ApiService._internal();

  String? _token;

  void setToken(String? token) {
    _token = token;
  }

  Map<String, String> get _headers => {
    'Content-Type': 'application/json',
    if (_token != null) 'Authorization': 'Bearer $_token',
  };

  // ==================== AUTH ENDPOINTS ====================

  Future<Map<String, dynamic>> login(String email, String password) async {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/login'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'email': email, 'password': password}),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Login failed');
    }
  }

  // ==================== ADMIN ENDPOINTS ====================

  // Dashboard
  Future<DashboardStats> getAdminDashboard() async {
    final response = await http.get(
      Uri.parse('$baseUrl/admin/dashboard'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      return DashboardStats.fromJson(jsonDecode(response.body));
    } else {
      throw Exception('Failed to load dashboard stats');
    }
  }

  // Announcements
  Future<List<Announcement>> getAnnouncements() async {
    final response = await http.get(
      Uri.parse('$baseUrl/admin/announcements'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => Announcement.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load announcements');
    }
  }

  Future<Announcement> createAnnouncement(String title, String content) async {
    final response = await http.post(
      Uri.parse('$baseUrl/admin/announcements'),
      headers: _headers,
      body: jsonEncode({'title': title, 'content': content}),
    );

    if (response.statusCode == 201) {
      final data = jsonDecode(response.body);
      return Announcement.fromJson(data['announcement']);
    } else {
      throw Exception('Failed to create announcement');
    }
  }

  // Requests
  Future<List<Request>> getAdminRequests() async {
    final response = await http.get(
      Uri.parse('$baseUrl/admin/requests'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => Request.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load requests');
    }
  }

  Future<Request> replyToRequest(int requestId, String reply, String status) async {
    final response = await http.put(
      Uri.parse('$baseUrl/admin/requests/$requestId/reply'),
      headers: _headers,
      body: jsonEncode({'admin_reply': reply, 'status': status}),
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return Request.fromJson(data['request']);
    } else {
      throw Exception('Failed to reply to request');
    }
  }

  // Residents
  Future<List<User>> getResidents() async {
    final response = await http.get(
      Uri.parse('$baseUrl/admin/residents'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => User.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load residents');
    }
  }

  Future<User> addResident(String name, String email, String password, String apartmentNumber) async {
    final response = await http.post(
      Uri.parse('$baseUrl/admin/residents'),
      headers: _headers,
      body: jsonEncode({
        'name': name,
        'email': email,
        'password': password,
        'apartment_number': apartmentNumber,
      }),
    );

    if (response.statusCode == 201) {
      final data = jsonDecode(response.body);
      return User.fromJson(data['resident']);
    } else {
      throw Exception('Failed to add resident');
    }
  }

  // Dues
  Future<List<Due>> getAdminDues() async {
    final response = await http.get(
      Uri.parse('$baseUrl/admin/dues'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => Due.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load dues');
    }
  }

  Future<Due> assignDue(int userId, double amount, String month) async {
    final response = await http.post(
      Uri.parse('$baseUrl/admin/dues'),
      headers: _headers,
      body: jsonEncode({
        'user_id': userId,
        'amount': amount,
        'month': month,
      }),
    );

    if (response.statusCode == 201) {
      final data = jsonDecode(response.body);
      return Due.fromJson(data['due']);
    } else {
      throw Exception('Failed to assign due');
    }
  }

  Future<Due> markDueAsPaid(int dueId) async {
    final response = await http.put(
      Uri.parse('$baseUrl/admin/dues/$dueId/pay'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return Due.fromJson(data['due']);
    } else {
      throw Exception('Failed to mark due as paid');
    }
  }

  // Invoices
  Future<List<Invoice>> getInvoices() async {
    final response = await http.get(
      Uri.parse('$baseUrl/admin/invoices'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => Invoice.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load invoices');
    }
  }

  Future<Invoice> addInvoice(String title, double amount, String date) async {
    final response = await http.post(
      Uri.parse('$baseUrl/admin/invoices'),
      headers: _headers,
      body: jsonEncode({
        'title': title,
        'amount': amount,
        'date': date,
      }),
    );

    if (response.statusCode == 201) {
      final data = jsonDecode(response.body);
      return Invoice.fromJson(data['invoice']);
    } else {
      throw Exception('Failed to add invoice');
    }
  }

  // AI Invoice Analysis
  Future<Map<String, dynamic>> analyzeInvoice(String imagePath) async {
    var request = http.MultipartRequest(
      'POST',
      Uri.parse('$baseUrl/ai/analyze-invoice'),
    );

    if (_token != null) {
      request.headers['Authorization'] = 'Bearer $_token';
    }

    request.files.add(await http.MultipartFile.fromPath('file', imagePath));

    final streamedResponse = await request.send();
    final response = await http.Response.fromStream(streamedResponse);

    if (response.statusCode == 201) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Failed to analyze invoice');
    }
  }

  // ==================== RESIDENT ENDPOINTS ====================

  // Dues
  Future<List<Due>> getMyDues() async {
    final response = await http.get(
      Uri.parse('$baseUrl/resident/my-dues'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => Due.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load dues');
    }
  }

  Future<Due> payDue(int dueId) async {
    final response = await http.post(
      Uri.parse('$baseUrl/resident/pay-due/$dueId'),
      headers: _headers,
      body: jsonEncode({}),
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return Due.fromJson(data['due']);
    } else {
      throw Exception('Failed to pay due');
    }
  }

  // Announcements (resident view)
  Future<List<Announcement>> getResidentAnnouncements() async {
    final response = await http.get(
      Uri.parse('$baseUrl/resident/announcements'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => Announcement.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load announcements');
    }
  }

  // Requests
  Future<List<Request>> getMyRequests() async {
    final response = await http.get(
      Uri.parse('$baseUrl/resident/requests'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => Request.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load my requests');
    }
  }

  Future<List<Request>> getAllRequests() async {
    final response = await http.get(
      Uri.parse('$baseUrl/resident/all-requests'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => Request.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load all requests');
    }
  }

  Future<Request> createRequest(String subject, String description) async {
    final response = await http.post(
      Uri.parse('$baseUrl/resident/requests'),
      headers: _headers,
      body: jsonEncode({
        'subject': subject,
        'description': description,
      }),
    );

    if (response.statusCode == 201) {
      final data = jsonDecode(response.body);
      return Request.fromJson(data['request']);
    } else {
      throw Exception('Failed to create request');
    }
  }

  // ==================== VISITOR CODES ====================

  Future<List<VisitorCode>> getVisitorCodes() async {
    final response = await http.get(
      Uri.parse('$baseUrl/resident/visitor-codes'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => VisitorCode.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load visitor codes');
    }
  }

  Future<VisitorCode> createVisitorCode({
    required String visitorName,
    String? visitorPhone,
    required String codeType,
    required int durationMinutes,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/resident/visitor-codes'),
      headers: _headers,
      body: jsonEncode({
        'visitor_name': visitorName,
        'visitor_phone': visitorPhone ?? '',
        'code_type': codeType,
        'duration_minutes': durationMinutes,
      }),
    );

    if (response.statusCode == 201) {
      final data = jsonDecode(response.body);
      return VisitorCode.fromJson(data['code']);
    } else {
      throw Exception('Failed to create visitor code');
    }
  }

  Future<void> deleteVisitorCode(int codeId) async {
    final response = await http.delete(
      Uri.parse('$baseUrl/resident/visitor-codes/$codeId'),
      headers: _headers,
    );

    if (response.statusCode != 200) {
      throw Exception('Failed to delete visitor code');
    }
  }

  // ==================== POLLS (ADMIN) ====================

  Future<List<Poll>> getAdminPolls() async {
    final response = await http.get(
      Uri.parse('$baseUrl/admin/polls'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => Poll.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load polls');
    }
  }

  Future<Poll> createPoll({
    required String title,
    String? description,
    required int durationDays,
    required List<String> options,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/admin/polls'),
      headers: _headers,
      body: jsonEncode({
        'title': title,
        'description': description,
        'duration_days': durationDays,
        'options': options,
      }),
    );

    if (response.statusCode == 201) {
      final data = jsonDecode(response.body);
      return Poll.fromJson(data['poll']);
    } else {
      throw Exception('Failed to create poll');
    }
  }

  Future<PollDetails> getPollDetails(int pollId) async {
    final response = await http.get(
      Uri.parse('$baseUrl/admin/polls/$pollId'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      return PollDetails.fromJson(jsonDecode(response.body));
    } else {
      throw Exception('Failed to load poll details');
    }
  }

  Future<void> deletePoll(int pollId) async {
    final response = await http.delete(
      Uri.parse('$baseUrl/admin/polls/$pollId'),
      headers: _headers,
    );

    if (response.statusCode != 200) {
      throw Exception('Failed to delete poll');
    }
  }

  // ==================== POLLS (RESIDENT) ====================

  Future<List<Poll>> getResidentPolls() async {
    final response = await http.get(
      Uri.parse('$baseUrl/resident/polls'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => Poll.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load polls');
    }
  }

  Future<void> voteOnPoll(int pollId, int optionId) async {
    final response = await http.post(
      Uri.parse('$baseUrl/resident/polls/$pollId/vote'),
      headers: _headers,
      body: jsonEncode({'option_id': optionId}),
    );

    if (response.statusCode != 200) {
      final error = jsonDecode(response.body);
      throw Exception(error['message'] ?? 'Failed to vote');
    }
  }
}
