from django.shortcuts import render, redirect

from .forms import OfficeTypeForm, BuildingForm, OfficeForm

# Create your views here.
def offices_view(request):
    return render(
        request,
        'view/offices.html'
    )

def office_type_view(request):
    return render(request, '/templates/forms/office_form.html')

def create_office_type_view(request):
    if request.method == 'POST':
        form = OfficeTypeForm(request.POST)
        
        if form.is_valid():
            form.save()

            return redirect('offices')
        
    else:
        form = OfficeTypeForm()

    return render(
        request, 
        'forms/office_form.html',
        {
            'form': form,
            'form_title': 'Create Office Type'
        }
    )

def create_buildings_view(request):
    if request.method == 'POST':
        form = OfficeForm(request.POST)

        if form.is_valid():
            form.save()

            return redirect('offices')
        
    else:
        form = BuildingForm()

    return render(
        request, 
        'forms/office_form.html',
        {
            'form': form,
            'form_title': 'Create Building',
        }
    )

def create_office_view(request):
    if request.method == 'POST':
        form = OfficeForm(request.POST)

        if form.is_valid():
            form.save()

            return redirect('offices')
        
    else:
        form = OfficeForm()

    return render(
        request, 
        'forms/office_form.html',
        {
            'form': form,
            'form_title': 'Create Offices',
        }
    )

