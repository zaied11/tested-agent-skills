// Looks fine in English, wrong in Arabic in four places.
// Try:  python scripts/flutter_rtl_check.py examples/product_card.dart
import 'package:flutter/material.dart';

class ProductCard extends StatelessWidget {
  const ProductCard({super.key, required this.name, required this.price});

  final String name;
  final String price;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.only(left: 16),
      margin: const EdgeInsets.fromLTRB(8, 4, 24, 4),
      alignment: Alignment.centerLeft,
      child: Text('$name  $price', textAlign: TextAlign.left),
    );
  }
}
