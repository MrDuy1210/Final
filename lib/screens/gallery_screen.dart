import 'package:flutter/material.dart';
import '../utils/app_colors.dart';
import '../services/drawing_service.dart';
import '../services/api_client.dart';
import 'drawing_screen.dart';

class GalleryScreen extends StatefulWidget {
  const GalleryScreen({super.key});

  @override
  State<GalleryScreen> createState() => _GalleryScreenState();
}

class _GalleryScreenState extends State<GalleryScreen> {
  List<Map<String, dynamic>> _drawings = [];
  bool _isLoading = true;
  int _currentPage = 1;
  int _totalPages = 1;
  String _sortBy = 'updated_at';
  String _sortOrder = 'desc';

  @override
  void initState() {
    super.initState();
    _loadDrawings();
  }

  Future<void> _loadDrawings() async {
    setState(() => _isLoading = true);
    try {
      final result = await DrawingService.getDrawings(
        page: _currentPage,
        sortBy: _sortBy,
        sortOrder: _sortOrder,
      );
      setState(() {
        _drawings = List<Map<String, dynamic>>.from(result['items'] ?? []);
        _totalPages = result['total_pages'] ?? 1;
      });
    } on ApiException catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(e.message), backgroundColor: Colors.red),
        );
      }
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Không thể tải danh sách tranh'),
            backgroundColor: Colors.red,
          ),
        );
      }
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Thư viện tranh'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            tooltip: 'Tải lại',
            onPressed: _loadDrawings,
          ),
          IconButton(
            icon: const Icon(Icons.sort),
            tooltip: 'Sắp xếp',
            onPressed: () => _showSortDialog(context),
          ),
        ],
      ),
      body: _buildBody(),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () async {
          await Navigator.push(
            context,
            MaterialPageRoute(builder: (_) => const DrawingScreen()),
          );
          _loadDrawings();
        },
        icon: const Icon(Icons.add),
        label: const Text('Vẽ mới'),
        backgroundColor: AppColors.primary,
        foregroundColor: Colors.white,
      ),
    );
  }

  Widget _buildBody() {
    if (_isLoading) return const Center(child: CircularProgressIndicator());
    if (_drawings.isEmpty) return _buildEmptyState();
    return _buildGalleryGrid();
  }

  Widget _buildEmptyState() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.image_not_supported_outlined, size: 80, color: Colors.grey[300]),
          const SizedBox(height: 16),
          Text(
            'Chưa có bức tranh nào',
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.w500, color: Colors.grey[600]),
          ),
          const SizedBox(height: 8),
          Text(
            'Hãy bắt đầu vẽ bức tranh đầu tiên!',
            style: TextStyle(fontSize: 14, color: Colors.grey[400]),
          ),
        ],
      ),
    );
  }

  Widget _buildGalleryGrid() {
    return Padding(
      padding: const EdgeInsets.all(16),
      child: GridView.builder(
        gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
          crossAxisCount: 2,
          crossAxisSpacing: 12,
          mainAxisSpacing: 12,
          childAspectRatio: 0.85,
        ),
        itemCount: _drawings.length,
        itemBuilder: (context, index) => _buildDrawingCard(_drawings[index], index),
      ),
    );
  }

  Widget _buildDrawingCard(Map<String, dynamic> drawing, int index) {
    final createdAt = drawing['created_at'] ?? '';
    final dateStr = createdAt.length >= 10 ? createdAt.substring(0, 10) : createdAt;

    return GestureDetector(
      onTap: () => _showDrawingOptions(drawing),
      child: Card(
        elevation: 3,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Expanded(
              child: Container(
                decoration: BoxDecoration(
                  color: AppColors.primary.withOpacity(0.15),
                  borderRadius: const BorderRadius.only(
                    topLeft: Radius.circular(16),
                    topRight: Radius.circular(16),
                  ),
                ),
                child: const Center(
                  child: Icon(Icons.image_outlined, size: 48, color: AppColors.primary),
                ),
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    drawing['name'] ?? '',
                    style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
                  const SizedBox(height: 4),
                  Text(dateStr, style: TextStyle(fontSize: 11, color: Colors.grey[500])),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  // ──── Dialogs ────

  void _showDrawingOptions(Map<String, dynamic> drawing) {
    showModalBottomSheet(
      context: context,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (ctx) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.symmetric(vertical: 16),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Container(
                width: 40, height: 4,
                decoration: BoxDecoration(
                  color: Colors.grey[300],
                  borderRadius: BorderRadius.circular(2),
                ),
              ),
              const SizedBox(height: 16),
              Text(
                drawing['name'] ?? '',
                style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 8),
              _optionTile(
                icon: Icons.edit, color: AppColors.primary,
                title: 'Chỉnh sửa', subtitle: 'Mở và chỉnh sửa bức tranh',
                onTap: () => _openDrawing(ctx, drawing['id']),
              ),
              _optionTile(
                icon: Icons.copy, color: Colors.blue,
                title: 'Nhân bản', subtitle: 'Tạo bản sao bức tranh',
                onTap: () => _duplicateDrawing(ctx, drawing['id']),
              ),
              _optionTile(
                icon: Icons.drive_file_rename_outline, color: Colors.orange,
                title: 'Đổi tên', subtitle: 'Thay đổi tên bức tranh',
                onTap: () { Navigator.pop(ctx); _showRenameDialog(drawing); },
              ),
              _optionTile(
                icon: Icons.delete_outline, color: Colors.red,
                title: 'Xoá', subtitle: 'Xoá bức tranh vĩnh viễn',
                onTap: () { Navigator.pop(ctx); _showDeleteDialog(drawing); },
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _optionTile({
    required IconData icon,
    required Color color,
    required String title,
    required String subtitle,
    required VoidCallback onTap,
  }) {
    return ListTile(
      leading: Icon(icon, color: color),
      title: Text(title),
      subtitle: Text(subtitle),
      onTap: onTap,
    );
  }

  Future<void> _openDrawing(BuildContext ctx, String id) async {
    Navigator.pop(ctx);
    await Navigator.push(
      context,
      MaterialPageRoute(builder: (_) => DrawingScreen(drawingId: id)),
    );
    _loadDrawings();
  }

  Future<void> _duplicateDrawing(BuildContext ctx, String id) async {
    Navigator.pop(ctx);
    try {
      await DrawingService.duplicateDrawing(id);
      _loadDrawings();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Đã nhân bản thành công'), behavior: SnackBarBehavior.floating),
        );
      }
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Không thể nhân bản'), backgroundColor: Colors.red),
        );
      }
    }
  }

  void _showRenameDialog(Map<String, dynamic> drawing) {
    final controller = TextEditingController(text: drawing['name']);
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Đổi tên'),
        content: TextField(
          controller: controller,
          decoration: const InputDecoration(labelText: 'Tên mới', border: OutlineInputBorder()),
          autofocus: true,
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Huỷ')),
          ElevatedButton(
            onPressed: () async {
              Navigator.pop(ctx);
              try {
                await DrawingService.updateDrawing(drawing['id'], name: controller.text.trim());
                _loadDrawings();
                if (mounted) {
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(content: Text('Đã đổi tên thành công'), behavior: SnackBarBehavior.floating),
                  );
                }
              } catch (_) {
                if (mounted) {
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(content: Text('Không thể đổi tên'), backgroundColor: Colors.red),
                  );
                }
              }
            },
            child: const Text('Lưu'),
          ),
        ],
      ),
    );
  }

  void _showDeleteDialog(Map<String, dynamic> drawing) {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Xoá bức tranh'),
        content: const Text('Bạn có chắc chắn muốn xoá bức tranh này không? Hành động này không thể hoàn tác.'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Huỷ')),
          TextButton(
            onPressed: () async {
              Navigator.pop(ctx);
              try {
                await DrawingService.deleteDrawing(drawing['id']);
                _loadDrawings();
                if (mounted) {
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(
                      content: Text('Đã xoá bức tranh'),
                      backgroundColor: Colors.red,
                      behavior: SnackBarBehavior.floating,
                    ),
                  );
                }
              } catch (_) {
                if (mounted) {
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(content: Text('Không thể xoá'), backgroundColor: Colors.red),
                  );
                }
              }
            },
            child: const Text('Xoá', style: TextStyle(color: Colors.red)),
          ),
        ],
      ),
    );
  }

  void _showSortDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (ctx) => SimpleDialog(
        title: const Text('Sắp xếp theo'),
        children: [
          _sortOption(ctx, 'Mới nhất', 'updated_at', 'desc'),
          _sortOption(ctx, 'Cũ nhất', 'created_at', 'asc'),
          _sortOption(ctx, 'Tên A-Z', 'name', 'asc'),
        ],
      ),
    );
  }

  Widget _sortOption(BuildContext ctx, String label, String sortBy, String sortOrder) {
    return SimpleDialogOption(
      onPressed: () {
        Navigator.pop(ctx);
        setState(() { _sortBy = sortBy; _sortOrder = sortOrder; });
        _loadDrawings();
      },
      child: Text(label),
    );
  }
}
