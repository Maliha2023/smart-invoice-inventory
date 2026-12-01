import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  DollarSign,
  Download,
  Package,
  ShoppingBag,
} from 'lucide-react';
import { api, downloadInvoicePdf } from '../api/client';
import type { DashboardStats } from '../types';

export const DashboardPage: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get<DashboardStats>('/dashboard/stats/')
      .then((res) => setStats(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="py-12 text-center text-slate-500">
        Loading dashboard...
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="py-12 text-center text-rose-500">
        Failed to load dashboard statistics.
      </div>
    );
  }

  const cards = [
    {
      label: 'Active Products',
      value: stats.total_products,
      icon: Package,
      color: 'text-indigo-600 dark:text-indigo-400 bg-indigo-50 dark:bg-indigo-950/50',
    },
    {
      label: 'Low-Stock Alerts',
      value: stats.low_stock_count,
      icon: AlertTriangle,
      color:
        stats.low_stock_count > 0
          ? 'text-amber-600 dark:text-amber-400 bg-amber-50 dark:bg-amber-950/50'
          : 'text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/50',
    },
    {
      label: 'Total Orders',
      value: stats.total_orders,
      icon: ShoppingBag,
      color: 'text-sky-600 dark:text-sky-400 bg-sky-50 dark:bg-sky-950/50',
    },
    {
      label: 'Total Revenue',
      value: `$${Number(stats.total_revenue).toLocaleString(undefined, {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
      })}`,
      icon: DollarSign,
      color: 'text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/50',
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Dashboard</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Real-time inventory health, low-stock alerts, and sales overview.
          </p>
        </div>
        <Link
          to="/pos"
          className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium transition-colors"
        >
          + New POS Order
        </Link>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {cards.map(({ label, value, icon: Icon, color }) => (
          <div
            key={label}
            className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 flex items-center justify-between"
          >
            <div>
              <p className="text-sm text-slate-500 dark:text-slate-400">
                {label}
              </p>
              <p className="text-2xl font-bold mt-1">{value}</p>
            </div>
            <div className={`p-3 rounded-xl ${color}`}>
              <Icon className="h-6 w-6" />
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Low-Stock Alerts */}
        <section className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
            <div className="flex items-center gap-2 font-semibold">
              <AlertTriangle className="h-5 w-5 text-amber-500" />
              <span>Low-Stock Alerts</span>
            </div>
            <Link
              to="/products"
              className="text-xs font-medium text-indigo-600 dark:text-indigo-400 hover:underline"
            >
              Manage Stock →
            </Link>
          </div>
          {stats.low_stock_products.length === 0 ? (
            <div className="p-6 text-sm text-slate-500 dark:text-slate-400">
              All products are sufficiently stocked.
            </div>
          ) : (
            <div className="divide-y divide-slate-200 dark:divide-slate-800">
              {stats.low_stock_products.map((product) => (
                <div
                  key={product.id}
                  className="px-5 py-3 flex items-center justify-between"
                >
                  <div>
                    <p className="font-medium text-sm">{product.name}</p>
                    <p className="text-xs text-slate-500 dark:text-slate-400">
                      SKU: {product.sku} · Threshold: {product.low_stock_threshold}
                    </p>
                  </div>
                  <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-100 text-amber-800 dark:bg-amber-900/50 dark:text-amber-300">
                    {product.stock_quantity} left
                  </span>
                </div>
              ))}
            </div>
          )}
        </section>

        {/* Recent Orders */}
        <section className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
            <h2 className="font-semibold">Recent Invoices</h2>
            <Link
              to="/orders"
              className="text-xs font-medium text-indigo-600 dark:text-indigo-400 hover:underline"
            >
              View All →
            </Link>
          </div>
          {stats.recent_orders.length === 0 ? (
            <div className="p-6 text-sm text-slate-500 dark:text-slate-400">
              No orders created yet.
            </div>
          ) : (
            <div className="divide-y divide-slate-200 dark:divide-slate-800">
              {stats.recent_orders.map((order) => (
                <div
                  key={order.id}
                  className="px-5 py-3 flex items-center justify-between gap-3"
                >
                  <div>
                    <p className="font-medium text-sm">
                      {order.invoice_number}
                    </p>
                    <p className="text-xs text-slate-500 dark:text-slate-400">
                      {order.customer_name} · ${Number(order.total_amount).toFixed(2)}
                    </p>
                  </div>
                  <button
                    onClick={() =>
                      downloadInvoicePdf(order.id, order.invoice_number)
                    }
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800"
                  >
                    <Download className="h-3.5 w-3.5" />
                    PDF
                  </button>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
};
