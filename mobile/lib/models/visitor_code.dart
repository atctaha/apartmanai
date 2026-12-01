class VisitorCode {
  final int id;
  final int userId;
  final String code;
  final String visitorName;
  final String? visitorPhone;
  final String codeType; // 'single' or 'multiple'
  final DateTime validFrom;
  final DateTime validUntil;
  final int maxUses;
  final int currentUses;
  final bool isActive;
  final DateTime createdAt;
  final String? userName;
  final String? apartmentNumber;

  VisitorCode({
    required this.id,
    required this.userId,
    required this.code,
    required this.visitorName,
    this.visitorPhone,
    required this.codeType,
    required this.validFrom,
    required this.validUntil,
    required this.maxUses,
    required this.currentUses,
    required this.isActive,
    required this.createdAt,
    this.userName,
    this.apartmentNumber,
  });

  factory VisitorCode.fromJson(Map<String, dynamic> json) {
    return VisitorCode(
      id: json['id'],
      userId: json['user_id'],
      code: json['code'],
      visitorName: json['visitor_name'],
      visitorPhone: json['visitor_phone'],
      codeType: json['code_type'],
      validFrom: DateTime.parse(json['valid_from']).toLocal(),
      validUntil: DateTime.parse(json['valid_until']).toLocal(),
      maxUses: json['max_uses'],
      currentUses: json['current_uses'],
      isActive: json['is_active'],
      createdAt: DateTime.parse(json['created_at']).toLocal(),
      userName: json['user_name'],
      apartmentNumber: json['apartment_number'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'user_id': userId,
      'code': code,
      'visitor_name': visitorName,
      'visitor_phone': visitorPhone,
      'code_type': codeType,
      'valid_from': validFrom.toIso8601String(),
      'valid_until': validUntil.toIso8601String(),
      'max_uses': maxUses,
      'current_uses': currentUses,
      'is_active': isActive,
      'created_at': createdAt.toIso8601String(),
      'user_name': userName,
      'apartment_number': apartmentNumber,
    };
  }

  bool get isValid {
    final now = DateTime.now();
    return isActive &&
           now.isAfter(validFrom) &&
           now.isBefore(validUntil) &&
           currentUses < maxUses;
  }

  Duration get timeRemaining {
    final now = DateTime.now();
    if (now.isAfter(validUntil)) {
      return Duration.zero;
    }
    return validUntil.difference(now);
  }

  String get timeRemainingText {
    final remaining = timeRemaining;
    if (remaining == Duration.zero) {
      return 'Süresi dolmuş';
    }

    final hours = remaining.inHours;
    final minutes = remaining.inMinutes % 60;

    if (hours > 0) {
      return '$hours saat $minutes dakika kaldı';
    }
    return '$minutes dakika kaldı';
  }
}
