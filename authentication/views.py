from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.conf import settings
from twilio.rest import Client
from django.conf import settings

# Landing page
def landing(request):
    return render(request, "authentication/landingpage.html")

# Home page
@login_required(login_url='signin')
def home(request):
    return render(request, "authentication/index.html")

# Signup page
def signup(request):
    if request.method == "POST":
        username = request.POST['username']
        fname = request.POST['fname']
        lname = request.POST['lname']
        pass1 = request.POST['pass1']
        pass2 = request.POST['pass2']

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists please try some other username")
            return redirect('home')
    
        if len(username) > 10:
            messages.error(request, "Username must be under 10 characters")
            return redirect('home')

        if pass1 != pass2:
            messages.error(request, "Passwords do not match!")
            return redirect('home')
        
        if not username.isalnum():
            messages.error(request, "Username must be Alpha-Numeric")
            return redirect('home')

        myuser = User.objects.create_user(username=username, password=pass1)
        myuser.first_name = fname
        myuser.last_name = lname
        myuser.save()

        messages.success(request, "Your account has been successfully created.")
        return redirect('signin')
    
    return render(request, "authentication/signup.html")

        

# Signin page
def signin(request):
    if request.method == 'POST':
        username = request.POST['username']
        pass1 = request.POST['pass1']

        user = authenticate(username=username, password=pass1)

        if user is not None:
            login(request, user)
            fname = user.first_name
            return render(request, "authentication/index.html", {'fname': fname})
        else:
            messages.error(request, "Invalid Credentials!")
            return redirect('home')

    return render(request, "authentication/signin.html")

def signout(request):
    logout(request)
    return redirect('/')



from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Appointment
from django.contrib.auth.decorators import login_required

@login_required
def book(request):
    if request.method == 'POST':
        full_name = request.POST['full_name']
        date = request.POST['date']
        time = request.POST['time']
        service_type = request.POST['service_type']
        notes = request.POST.get('notes', '')

        Appointment.objects.create(
            user=request.user,
            full_name=full_name,
            date=date,
            time=time,
            service_type=service_type,
            notes=notes
        )
        messages.success(request, "Appointment booked successfully.")
        return redirect('dashboard')  # Redirect after booking

    # ✅ Return booking page on GET request
    return render(request, 'book.html')


from django.contrib.auth.decorators import login_required
from .models import Appointment

@login_required
def dashboard(request):
    appointments = Appointment.objects.filter(user=request.user).order_by('date', 'time')
    return render(request, 'dashboard.html', {
        'appointments': appointments
    })
from django.contrib.auth import logout
from django.shortcuts import redirect

def signout(request):
    logout(request)
    return redirect('landing')

from django.shortcuts import get_object_or_404
from django.contrib import messages

@login_required
def cancel_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id, user=request.user)
    appointment.delete()
    messages.success(request, "Your appointment has been canceled.")
    return redirect('dashboard')

def about(request):
    return render(request, 'about.html')

def services(request):
    return render(request, 'services.html')


def team(request):
    return render(request, 'team.html')

def tips(request):
    return render(request, 'tips.html')

from django.shortcuts import render, redirect
from .models import Testimonial
from .forms import TestimonialForm
from django.contrib import messages

def testimonials(request):
    testimonials = Testimonial.objects.order_by('-created_at')[:10]  # show latest 10
    form = TestimonialForm()
    return render(request, 'testimonials.html', {'testimonials': testimonials, 'form': form})

def submit_testimonial(request):
    if request.method == 'POST':
        form = TestimonialForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you for your feedback!")
        else:
            messages.error(request, "There was an error submitting your testimonial.")
    return redirect('testimonials')
