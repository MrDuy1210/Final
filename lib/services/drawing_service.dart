import 'dart:ui';
import 'api_client.dart';
import '../models/drawing_point.dart';
import '../models/text_item.dart';

class DrawingService {
  static String _colorToHex(Color color) {
    return '#${color.value.toRadixString(16).padLeft(8, '0').substring(2, 8).toUpperCase()}';
  }

  static Color _hexToColor(String hex) {
    hex = hex.replaceAll('#', '');
    if (hex.length == 6) hex = 'FF$hex';
    return Color(int.parse(hex, radix: 16));
  }

  /// Lay danh sach buc tranh
  static Future<Map<String, dynamic>> getDrawings({
    int page = 1,
    int pageSize = 20,
    String search = '',
    String sortBy = 'updated_at',
    String sortOrder = 'desc',
  }) async {
    final params = <String, String>{
      'page': page.toString(),
      'page_size': pageSize.toString(),
      'sort_by': sortBy,
      'sort_order': sortOrder,
    };
    if (search.isNotEmpty) params['search'] = search;
    return await ApiClient.get('/drawings', queryParams: params);
  }

  /// Tao buc tranh moi
  static Future<Map<String, dynamic>> createDrawing({
    required String name,
    double canvasWidth = 0,
    double canvasHeight = 0,
    String backgroundColor = '#FFFFFF',
    List<DrawingPoint?>? points,
    List<TextItem>? textItems,
  }) async {
    final body = <String, dynamic>{
      'name': name,
      'canvas_width': canvasWidth,
      'canvas_height': canvasHeight,
      'background_color': backgroundColor,
      'points': _serializePoints(points ?? []),
      'text_items': _serializeTextItems(textItems ?? []),
    };
    return await ApiClient.post('/drawings', body: body);
  }

  /// Lay chi tiet buc tranh
  static Future<Map<String, dynamic>> getDrawing(String id) async {
    return await ApiClient.get('/drawings/$id');
  }

  /// Cap nhat buc tranh
  static Future<Map<String, dynamic>> updateDrawing(
    String id, {
    String? name,
    double? canvasWidth,
    double? canvasHeight,
    List<DrawingPoint?>? points,
    List<TextItem>? textItems,
  }) async {
    final body = <String, dynamic>{};
    if (name != null) body['name'] = name;
    if (canvasWidth != null) body['canvas_width'] = canvasWidth;
    if (canvasHeight != null) body['canvas_height'] = canvasHeight;
    if (points != null) body['points'] = _serializePoints(points);
    if (textItems != null) body['text_items'] = _serializeTextItems(textItems);
    return await ApiClient.put('/drawings/$id', body: body);
  }

  /// Xoa buc tranh
  static Future<Map<String, dynamic>> deleteDrawing(String id) async {
    return await ApiClient.delete('/drawings/$id');
  }

  /// Nhan ban buc tranh
  static Future<Map<String, dynamic>> duplicateDrawing(String id) async {
    return await ApiClient.post('/drawings/$id/duplicate');
  }

  /// Upload thumbnail
  static Future<Map<String, dynamic>> uploadThumbnail(String id, String filePath) async {
    return await ApiClient.uploadFile('/drawings/$id/thumbnail', filePath, 'file');
  }

  // ──── Serialization helpers ────

  static List<Map<String, dynamic>> _serializePoints(List<DrawingPoint?> points) {
    final result = <Map<String, dynamic>>[];
    for (int i = 0; i < points.length; i++) {
      final point = points[i];
      if (point == null) {
        result.add({
          'offset_x': 0,
          'offset_y': 0,
          'stroke_width': 0,
          'color': '#000000',
          'is_eraser': false,
          'is_separator': true,
          'sort_order': i,
        });
      } else {
        result.add({
          'offset_x': point.offset.dx,
          'offset_y': point.offset.dy,
          'stroke_width': point.strokeWidth,
          'color': _colorToHex(point.color),
          'is_eraser': point.isEraser,
          'is_separator': false,
          'sort_order': i,
        });
      }
    }
    return result;
  }

  static List<Map<String, dynamic>> _serializeTextItems(List<TextItem> items) {
    return items.asMap().entries.map((entry) {
      final i = entry.key;
      final item = entry.value;
      return {
        'offset_x': item.offset.dx,
        'offset_y': item.offset.dy,
        'text': item.text,
        'color': _colorToHex(item.color),
        'font_size': item.fontSize,
        'is_emoji': item.isEmoji,
        'sort_order': i,
      };
    }).toList();
  }

  /// Deserialization: chuyen du lieu API thanh DrawingPoint list
  static List<DrawingPoint?> deserializePoints(List<dynamic> data) {
    final result = <DrawingPoint?>[];
    for (final item in data) {
      if (item['is_separator'] == true) {
        result.add(null);
      } else {
        result.add(DrawingPoint(
          offset: Offset(
            (item['offset_x'] as num).toDouble(),
            (item['offset_y'] as num).toDouble(),
          ),
          strokeWidth: (item['stroke_width'] as num).toDouble(),
          color: _hexToColor(item['color']),
          isEraser: item['is_eraser'] ?? false,
        ));
      }
    }
    return result;
  }

  /// Deserialization: chuyen du lieu API thanh TextItem list
  static List<TextItem> deserializeTextItems(List<dynamic> data) {
    return data.map((item) {
      return TextItem(
        offset: Offset(
          (item['offset_x'] as num).toDouble(),
          (item['offset_y'] as num).toDouble(),
        ),
        text: item['text'],
        color: _hexToColor(item['color']),
        fontSize: (item['font_size'] as num).toDouble(),
        isEmoji: item['is_emoji'] ?? false,
      );
    }).toList();
  }
}
