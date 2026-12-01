import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:mobile/main.dart';

void main() {
  testWidgets('AptiSafe app smoke test', (WidgetTester tester) async {
    // Build our app and trigger a frame.
    await tester.pumpWidget(const AptiSafeApp());

    // Verify that login screen loads
    expect(find.text('AptiSafe AI'), findsOneWidget);
  });
}
