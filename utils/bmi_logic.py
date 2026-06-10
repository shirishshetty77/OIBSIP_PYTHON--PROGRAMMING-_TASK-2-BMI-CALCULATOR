"""
BMI Logic Module
Handles all BMI calculations, health analytics, and recommendations.
"""

class BMICalculator:
    """Core BMI calculation and health analytics engine."""

    # BMI category thresholds
    CATEGORIES = [
        (0,    18.5, "Underweight",    "#4FC3F7", "⚠️"),
        (18.5, 25.0, "Normal Weight",  "#66BB6A", "✅"),
        (25.0, 30.0, "Overweight",     "#FFA726", "⚠️"),
        (30.0, 35.0, "Obese (Class I)","#EF5350", "🚨"),
        (35.0, 40.0, "Obese (Class II)","#E53935","🚨"),
        (40.0, 999,  "Obese (Class III)","#B71C1C","🚨"),
    ]

    # Activity level multipliers (Harris-Benedict)
    ACTIVITY_MULTIPLIERS = {
        "Sedentary":         1.2,
        "Lightly Active":    1.375,
        "Moderately Active": 1.55,
        "Very Active":       1.725,
        "Extra Active":      1.9,
    }

    @staticmethod
    def calculate_bmi(weight_kg: float, height_m: float) -> float:
        """Calculate BMI from weight (kg) and height (meters)."""
        if height_m <= 0:
            raise ValueError("Height must be greater than zero.")
        return round(weight_kg / (height_m ** 2), 2)

    @staticmethod
    def lbs_to_kg(lbs: float) -> float:
        return round(lbs * 0.453592, 2)

    @staticmethod
    def kg_to_lbs(kg: float) -> float:
        return round(kg * 2.20462, 2)

    @staticmethod
    def feet_inches_to_cm(feet: float, inches: float) -> float:
        return round((feet * 30.48) + (inches * 2.54), 2)

    @staticmethod
    def cm_to_m(cm: float) -> float:
        return cm / 100.0

    @classmethod
    def get_category(cls, bmi: float) -> dict:
        """Return category info dict for a given BMI."""
        for low, high, label, color, icon in cls.CATEGORIES:
            if low <= bmi < high:
                return {"label": label, "color": color, "icon": icon}
        return {"label": "Unknown", "color": "#FFFFFF", "icon": "❓"}

    @classmethod
    def get_bmi_gauge_percent(cls, bmi: float) -> float:
        """Return 0-100 percentage for gauge (capped at BMI 40)."""
        return min(max(bmi / 40.0 * 100, 0), 100)

    @classmethod
    def calculate_bmr(cls, weight_kg: float, height_cm: float, age: int, gender: str) -> float:
        """Calculate Basal Metabolic Rate using Mifflin-St Jeor equation."""
        if gender.lower() == "male":
            return 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
        else:
            return 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

    @classmethod
    def calculate_tdee(cls, bmr: float, activity_level: str) -> float:
        """Calculate Total Daily Energy Expenditure."""
        multiplier = cls.ACTIVITY_MULTIPLIERS.get(activity_level, 1.2)
        return round(bmr * multiplier, 0)

    @classmethod
    def ideal_weight_range(cls, height_m: float) -> tuple:
        """Return (min_kg, max_kg) for normal BMI range at given height."""
        min_w = round(18.5 * height_m ** 2, 1)
        max_w = round(24.9 * height_m ** 2, 1)
        return min_w, max_w

    @classmethod
    def water_intake_liters(cls, weight_kg: float, activity_level: str) -> float:
        """Recommended daily water intake in liters."""
        base = weight_kg * 0.033
        bonus = 0.5 if activity_level in ("Very Active", "Extra Active") else 0.0
        return round(base + bonus, 1)

    @classmethod
    def get_health_insights(cls, bmi: float, weight_kg: float, height_m: float,
                             age: int, gender: str, activity_level: str) -> dict:
        """Generate comprehensive health insights and recommendations."""
        category = cls.get_category(bmi)
        height_cm = height_m * 100
        bmr = cls.calculate_bmr(weight_kg, height_cm, age, gender)
        tdee = cls.calculate_tdee(bmr, activity_level)
        ideal_min, ideal_max = cls.ideal_weight_range(height_m)
        water = cls.water_intake_liters(weight_kg, activity_level)

        # Personalized message
        if bmi < 18.5:
            main_msg = (
                "Your BMI indicates you are underweight. Focus on nutrient-dense foods, "
                "strength training, and consult a nutritionist for a personalized plan."
            )
            tips = [
                "🍳 Eat calorie-dense, nutritious foods",
                "🏋️ Include resistance/strength training",
                "🥤 Consume healthy fats and proteins",
                "💤 Sleep 8–9 hours nightly for recovery",
            ]
            exercise = "Light cardio + strength training 3×/week"
            sleep = "8–9 hours"
        elif bmi < 25.0:
            main_msg = (
                "Excellent! Your BMI is in the healthy range. Maintaining your current "
                "lifestyle with regular exercise and balanced nutrition will keep you thriving."
            )
            tips = [
                "🥗 Maintain a balanced, varied diet",
                "🏃 Continue regular aerobic exercise",
                "💧 Stay well-hydrated throughout the day",
                "💤 Aim for 7–8 hours of quality sleep",
            ]
            exercise = "Cardio + strength 4–5×/week"
            sleep = "7–8 hours"
        elif bmi < 30.0:
            main_msg = (
                "Your BMI is slightly above the healthy range. Small, consistent lifestyle "
                "changes — more movement and mindful eating — can make a big difference."
            )
            tips = [
                "🥦 Reduce processed foods and added sugars",
                "🚶 Add 30 min daily walking",
                "📊 Track meals with a food journal",
                "💤 Sleep 7–8 hours to regulate metabolism",
            ]
            exercise = "Cardio 5×/week + light strength training"
            sleep = "7–8 hours"
        else:
            main_msg = (
                "Your BMI suggests you may benefit from medical guidance. Small daily "
                "improvements and professional support can lead to meaningful health gains."
            )
            tips = [
                "🏥 Consult a healthcare provider",
                "🍽️ Focus on portion control",
                "🚶 Start with 20-min daily walks",
                "💤 Prioritize 7–8 hours of sleep",
            ]
            exercise = "Low-impact cardio daily (walk, swim, cycle)"
            sleep = "7–9 hours"

        return {
            "bmi": bmi,
            "category": category,
            "main_message": main_msg,
            "tips": tips,
            "bmr": round(bmr),
            "tdee": int(tdee),
            "ideal_weight_min": ideal_min,
            "ideal_weight_max": ideal_max,
            "water_intake": water,
            "exercise": exercise,
            "sleep": sleep,
        }
