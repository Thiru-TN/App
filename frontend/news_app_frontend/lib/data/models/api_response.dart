class ApiResponse<T> {
  final bool success;
  final T? data;
  final String? error;
  final PaginationInfo? pagination;
  
  ApiResponse({
    required this.success,
    this.data,
    this.error,
    this.pagination,
  });
  
  factory ApiResponse.success(T data, {PaginationInfo? pagination}) {
    return ApiResponse(
      success: true,
      data: data,
      pagination: pagination,
    );
  }
  
  factory ApiResponse.error(String error) {
    return ApiResponse(
      success: false,
      error: error,
    );
  }
}

class PaginationInfo {
  final int page;
  final int limit;
  final int total;
  final bool hasMore;
  
  PaginationInfo({
    required this.page,
    required this.limit,
    required this.total,
  }) : hasMore = (page * limit) < total;
  
  factory PaginationInfo.fromJson(Map<String, dynamic> json) {
    return PaginationInfo(
      page: json['page'] ?? 1,
      limit: json['limit'] ?? 20,
      total: json['total'] ?? 0,
    );
  }
  
  Map<String, dynamic> toJson() {
    return {
      'page': page,
      'limit': limit,
      'total': total,
      'has_more': hasMore,
    };
  }
}
