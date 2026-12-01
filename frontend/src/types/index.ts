export type UserRole = 'ADMIN' | 'STAFF';

export interface User {
  id: number;
  username: string;
  email: string;
  first_name?: string;
  last_name?: string;
  role: UserRole;
}

export interface AuthResponse {
  user: User;
  access: string;
  refresh: string;
}

export interface Product {
  id: number;
  sku: string;
  name: string;
  description: string;
  category: string;
  price: string;
  stock_quantity: number;
  low_stock_threshold: number;
  is_low_stock: boolean;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface OrderItem {
  id: number;
  product: number;
  product_name: string;
  unit_price: string;
  quantity: number;
  line_total: string;
}

export interface Order {
  id: number;
  invoice_number: string;
  customer_name: string;
  customer_email: string;
  created_by: number | null;
  created_by_username: string | null;
  total_amount: string;
  status: 'PAID' | 'PENDING' | 'CANCELLED';
  created_at: string;
  items: OrderItem[];
}

export interface DashboardStats {
  total_products: number;
  low_stock_count: number;
  total_orders: number;
  total_revenue: string;
  low_stock_products: Product[];
  recent_orders: Order[];
}

export interface CartItem {
  product: Product;
  quantity: number;
}
