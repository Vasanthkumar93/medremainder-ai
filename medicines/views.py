from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Medicine, StockHistory
from .forms import MedicineForm


@login_required
def medicine_list(request):
    medicines = Medicine.objects.filter(user=request.user)
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()
    if query:
        medicines = medicines.filter(name__icontains=query)
    if category:
        medicines = medicines.filter(category=category)
    return render(request, 'medicines/list.html', {'medicines': medicines, 'query': query, 'category': category})


@login_required
def medicine_detail(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk, user=request.user)
    if request.method == 'POST':
        try:
            new_quantity = int(request.POST.get('stock_quantity', medicine.stock_quantity))
            change_reason = request.POST.get('change_reason', '').strip()
            if new_quantity < 0:
                raise ValueError
            if change_reason:
                StockHistory.objects.create(
                    medicine=medicine,
                    previous_quantity=medicine.stock_quantity,
                    new_quantity=new_quantity,
                    change_reason=change_reason,
                    recorded_by=request.user,
                )
                medicine.stock_quantity = new_quantity
                medicine.save(update_fields=['stock_quantity', 'updated_at'])
                messages.success(request, 'Stock quantity updated.')
                return redirect('medicines:detail', pk=pk)
        except (TypeError, ValueError):
            messages.error(request, 'Enter a valid stock quantity and reason.')
    return render(request, 'medicines/detail.html', {'medicine': medicine})


@login_required
def medicine_create(request):
    if request.method == 'POST':
        form = MedicineForm(request.POST)
        if form.is_valid():
            medicine = form.save(commit=False)
            medicine.user = request.user
            medicine.save()
            messages.success(request, 'Medicine added.')
            return redirect('medicines:list')
    else:
        form = MedicineForm()
    return render(request, 'medicines/form.html', {'form': form, 'title': 'Add Medicine'})


@login_required
def medicine_edit(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk, user=request.user)
    if request.method == 'POST':
        form = MedicineForm(request.POST, instance=medicine)
        if form.is_valid():
            form.save()
            messages.success(request, 'Medicine updated.')
            return redirect('medicines:detail', pk=pk)
    else:
        form = MedicineForm(instance=medicine)
    return render(request, 'medicines/form.html', {'form': form, 'title': 'Edit Medicine'})


@login_required
def medicine_delete(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk, user=request.user)
    if request.method == 'POST':
        medicine.delete()
        messages.success(request, 'Medicine deleted.')
        return redirect('medicines:list')
    return render(request, 'medicines/delete.html', {'medicine': medicine})

# Create your views here.
