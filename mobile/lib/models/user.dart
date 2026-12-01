class User {
  final int id;
  final String name;
  final String? apartmentNumber;
  final String email;
  final String role; // 'admin' or 'resident'

  User({
    required this.id,
    required this.name,
    this.apartmentNumber,
    required this.email,
    required this.role,
  });

  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'],
      name: json['name'],
      apartmentNumber: json['apartment_number'],
      email: json['email'],
      role: json['role'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'apartment_number': apartmentNumber,
      'email': email,
      'role': role,
    };
  }

  bool isAdmin() => role == 'admin';
  bool isResident() => role == 'resident';
}
