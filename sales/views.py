from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import HttpResponse
from .models import Sale
from .forms import SaleForm

import json
from datetime import date, timedelta
import csv
from reportlab.pdfgen import canvas


def home(request):

    if request.user.is_authenticated:
        sales = Sale.objects.filter(added_by=request.user)

        total_sales = sum(s.quantity * s.price for s in sales)
        total_items = sum(s.quantity for s in sales)

        context = {
            'total_sales': total_sales,
            'total_items': total_items,
            'sales_count': sales.count(),
        }
    else:
        context = {}

    return render(request, 'home.html', context)


@login_required
def add_sale(request):

    if request.method == 'POST':
        form = SaleForm(request.POST)

        if form.is_valid():
            sale = form.save(commit=False)
            sale.added_by = request.user
            sale.save()
            return redirect('sales_list')
    else:
        form = SaleForm()

    return render(request, 'add_sale.html', {'form': form})


@login_required
def sales_list(request):

    query = request.GET.get('q', '').strip()

    
    sales = Sale.objects.filter(
        added_by=request.user
    ).order_by('-date')

    if query:
        sales = sales.filter(
            Q(product_name__icontains=query) |
            Q(category__icontains=query)
        )

    paginator = Paginator(sales, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': query,
    }

    return render(request, 'sales_list.html', context)


@login_required
def update_sale(request, pk):

    sale = get_object_or_404(Sale, pk=pk, added_by=request.user)

    if request.method == 'POST':
        form = SaleForm(request.POST, instance=sale)

        if form.is_valid():
            form.save()
            return redirect('sales_list')
    else:
        form = SaleForm(instance=sale)

    return render(request, 'add_sale.html', {'form': form})


@login_required
def delete_sale(request, pk):

    sale = get_object_or_404(Sale, pk=pk, added_by=request.user)

    if request.method == 'POST':
        sale.delete()
        return redirect('sales_list')

    return render(request, 'delete_confirm.html', {'sale': sale})


@login_required
def analytics(request):

    sales = Sale.objects.filter(added_by=request.user)

    filter_type = request.GET.get('filter', 'all')
    today = date.today()

    if filter_type == 'today':
        sales = sales.filter(date=today)

    elif filter_type == 'week':
        start_week = today - timedelta(days=today.weekday())
        sales = sales.filter(date__gte=start_week)

    elif filter_type == 'month':
        sales = sales.filter(
            date__year=today.year,
            date__month=today.month
        )

    total_sales = 0
    total_items = 0
    highest_sale = 0
    best_product = None
    max_quantity = 0

    category_data = {}
    product_totals = {}

    chart_labels = []
    chart_data = []

    for sale in sales:

        sale_value = sale.quantity * sale.price

        total_sales += sale_value
        total_items += sale.quantity

        if sale.quantity > max_quantity:
            max_quantity = sale.quantity
            best_product = sale.product_name

        if sale_value > highest_sale:
            highest_sale = sale_value

        category_data[sale.category] = (
            category_data.get(sale.category, 0) + sale_value
        )

        product_totals[sale.product_name] = (
            product_totals.get(sale.product_name, 0) + sale.quantity
        )

        chart_labels.append(str(sale.date))
        chart_data.append(float(sale_value))

    sales_count = sales.count()
    average_sale = total_sales / sales_count if sales_count > 0 else 0

    top_products = sorted(
        product_totals.items(),
        key=lambda x: x[1],
        reverse=True
    )[:5]

    insights = []

    if sales_count == 0:
        insights.append("No sales data available yet.")
    else:

        if average_sale > 5000:
            insights.append("Sales performance is strong compared to average orders.")

        if total_sales < 10000:
            insights.append("Sales are relatively low. Consider promotions.")

        if best_product:
            insights.append(f"Best selling product: {best_product}")

        if category_data:
            top_category = max(category_data, key=category_data.get)
            insights.append(f"Top performing category: {top_category}")

        if total_items > 50:
            insights.append("High product movement detected this period.")

    context = {
        "total_sales": total_sales,
        "total_items": total_items,
        "average_sale": round(average_sale, 2),
        "best_product": best_product,
        "highest_sale": highest_sale,
        "sales_count": sales_count,
        "insights": insights,
        "chart_labels": json.dumps(chart_labels),
        "chart_data": json.dumps(chart_data),
        "category_labels": json.dumps(list(category_data.keys())),
        "category_values": json.dumps(list(category_data.values())),
        "product_labels": json.dumps([p[0] for p in top_products]),
        "product_values": json.dumps([p[1] for p in top_products]),
        "filter_type": filter_type,
    }

    return render(request, "analytics.html", context)


@login_required
def export_csv(request):

    sales = Sale.objects.filter(added_by=request.user)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="sales.csv"'

    writer = csv.writer(response)
    writer.writerow(['Product', 'Category', 'Quantity', 'Price', 'Date'])

    for sale in sales:
        writer.writerow([
            sale.product_name,
            sale.category,
            sale.quantity,
            sale.price,
            sale.date
        ])

    return response


@login_required
def export_pdf(request):

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="sales.pdf"'

    p = canvas.Canvas(response)

    y = 800
    p.drawString(200, y, "Sales Report")
    y -= 40

    sales = Sale.objects.filter(added_by=request.user)

    for sale in sales:
        text = f"{sale.product_name} | {sale.category} | Qty:{sale.quantity} | ₹{sale.price}"
        p.drawString(50, y, text)
        y -= 25

        if y < 50:
            p.showPage()
            y = 800

    p.save()
    return response