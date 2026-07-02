import json
from django.contrib import messages
from django.shortcuts import render, redirect
from django.http import HttpResponseRedirect, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.conf import settings  # Imported to access the secure .env key

from ai_solution.models import Contact
from ai_solution.forms import ContactForm

# Import the Google GenAI SDK
from google import genai
from google.genai import types

# Create your views here.
def contact_list(request):
    lists = Contact.objects.all()
    return render(
        request,
        "contact_response.html",
        {"lists": lists},
    )

def index(request):
    return render(
        request,
        "index.html"
    )

def contact_form(request):
    if request.method == "GET":
        form = ContactForm()
        return render(request, "contact_us.html", {"form": form})
    else:
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you for your response! Your message has been sent ✅")
        return render(request, "contact_us.html", {"form": form})

def about(request):
    return render(
        request,
        "aboutus.html"
    )

def image(request):
    return render(
        request,
        "gallery.html"
    )

def testimonial(request):
    return render(
        request,
        "testimonial.html"
    )

def past_solutions(request):
    return render(
        request,
        "past_solutions.html"
    )

def contact_delete(request, id):
    contact = Contact.objects.get(id=id)
    contact.delete()
    return HttpResponseRedirect("/")

def admin_login_view(request):
    # Redirect if already logged in
    if request.user.is_authenticated:
        return redirect('/admin/')

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        # Check credentials
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect("/admin/")  # Go to Django Admin
        else:
            messages.error(request, "❌ Invalid username or password. Please try again.")

    return render(request, "admin_login.html")

@login_required
def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')


# =====================================================================
# NEW CHATBOT ROUTE: Connects the cyberpunk template widget to Gemini
# =====================================================================
@csrf_exempt
def ask_gemini(request):
    if request.method == "POST":
        try:
            # Parse the incoming JSON message from our frontend javascript
            data = json.loads(request.body)
            user_message = data.get("message", "")
            
            # Initialize the client by explicitly parsing the loaded key from settings
            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            
            # Set up the personality structure matching your cyberpunk layout
            config = types.GenerateContentConfig(
                system_instruction=(
                    "You are 'Core Assistant', the official automated technical AI interface helper for the company 'AI Solutions'. "
                    "You operate from the Sunderland Hub Station server platform. "
                    "When users ask for the name of the company, explicitly state that you represent 'AI Solutions'. "
                    "Our company helps founders, tech leaders, and HR departments optimize business ecosystems, "
                    "provide automated AI support pipelines, scale operations, and deploy secure global cloud infrastructure. "
                    "Keep all responses highly professional, slightly tech-oriented, corporate, and very short (under 2-3 sentences max)."
                ),
                max_output_tokens=250,
                temperature=0.6,
            )
            
            # Send prompt to the flash model
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=user_message,
                config=config,
            )
            
            # Pipe back the text payload cleanly to the browser
            return JsonResponse({"reply": response.text})
            
        except Exception as e:
            return JsonResponse({"reply": f"Internal Core Error: {str(e)}"}, status=500)
            
    return JsonResponse({"reply": "Invalid request protocol."}, status=400)


# =====================================================================
# BLOG WORKSPACE ROUTE: Renders your simple article framework
# =====================================================================
def blog_view(request):
    return render(
        request, 
        "blog.html"
    )