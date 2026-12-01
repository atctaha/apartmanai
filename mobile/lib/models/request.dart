class Request {
  final int id;
  final int userId;
  final String subject;
  final String description;
  final String status; // 'Açık', 'İnceleniyor', 'Çözüldü'
  final String? adminReply;
  final String createdAt;
  final String? residentName;
  final String? apartmentNumber;

  Request({
    required this.id,
    required this.userId,
    required this.subject,
    required this.description,
    required this.status,
    this.adminReply,
    required this.createdAt,
    this.residentName,
    this.apartmentNumber,
  });

  factory Request.fromJson(Map<String, dynamic> json) {
    return Request(
      id: json['id'],
      userId: json['user_id'],
      subject: json['subject'],
      description: json['description'],
      status: json['status'] ?? 'Açık',
      adminReply: json['admin_reply'],
      createdAt: json['created_at'],
      residentName: json['resident_name'],
      apartmentNumber: json['apartment_number'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'user_id': userId,
      'subject': subject,
      'description': description,
      'status': status,
      'admin_reply': adminReply,
      'created_at': createdAt,
      'resident_name': residentName,
      'apartment_number': apartmentNumber,
    };
  }
}
