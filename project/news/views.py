from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Prediction

import joblib
import matplotlib.pyplot as plt
from io import BytesIO
import base64

# Load model and vectorizer
model = joblib.load("model.pkl")
vectorizer = joblib.load("vectorizer.pkl")


# =========================
# HOME PAGE (Prediction)
# =========================
@login_required
def home(request):
    result = None
    confidence = None

    if request.method == "POST":
        news_text = request.POST.get("news_text")
        print("DEBUG TEXT:", news_text)

        if news_text:
            transformed_text = vectorizer.transform([news_text])

            prediction = model.predict(transformed_text)[0]
            probability = model.predict_proba(transformed_text)[0]

            if prediction == 1:
                result = "Real News"
                confidence = round(probability[1] * 100, 2)
            else:
                result = "Fake News"
                confidence = round(probability[0] * 100, 2)

            # Save prediction with logged-in user
            Prediction.objects.create(
                user=request.user,
                text=news_text,
                result=result,
                confidence=confidence
            )

    return render(request, "home.html", {
        "result": result,
        "confidence": confidence
    })


# =========================
# HISTORY PAGE
# =========================
@login_required
def history(request):
    predictions = Prediction.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(request, "history.html", {
        "predictions": predictions
    })


# =========================
# DASHBOARD PAGE
# =========================
@login_required
def dashboard(request):
    user_predictions = Prediction.objects.filter(user=request.user)

    total = user_predictions.count()
    real = user_predictions.filter(result="Real News").count()
    fake = user_predictions.filter(result="Fake News").count()

    labels = ['Real News', 'Fake News']
    values = [real, fake]

    # Create Pie Chart
    fig, ax = plt.subplots()
    ax.pie(values, labels=labels, autopct='%1.1f%%')
    ax.set_title("Prediction Distribution")

    buffer = BytesIO()
    plt.savefig(buffer, format='png')
    buffer.seek(0)
    image_png = buffer.getvalue()
    buffer.close()

    chart = base64.b64encode(image_png).decode('utf-8')
    plt.close()

    return render(request, "dashboard.html", {
        "total": total,
        "real": real,
        "fake": fake,
        "chart": chart
    })