# 🛩️ AI Weekend Travel Buddy

A comprehensive multi-agent AI travel planning application built with Streamlit and Google Gemini AI for the **Cypher 2025 AI Weekend Travel Buddy Challenge**.

## 🚀 Features

### Multi-Agent Architecture
- **Explorer Agent**: Discovers top attractions and activities with detailed information
- **Budget Agent**: Creates realistic budget breakdowns and cost estimates
- **Food Agent**: Recommends restaurants, cafes, and local food experiences
- **Itinerary Agent**: Combines all agent insights into a cohesive 2-day weekend plan

### Key Capabilities
- ✅ Personalized 2-day weekend itineraries
- ✅ Budget-conscious planning with detailed breakdowns
- ✅ Local food recommendations based on dietary preferences
- ✅ Interest-based attraction suggestions
- ✅ Real-time itinerary generation
- ✅ Interactive web interface

## 🛠️ Setup Instructions

### Prerequisites
- Python 3.10 or higher
- Google Gemini API key (free tier supported)

### Installation

1. **Clone or create the project directory:**
   ```bash
   mkdir ai-travel-buddy
   cd ai-travel-buddy
   ```

2. **Create the Python files:**
   - Copy the main application code into `app.py`
   - Create `requirements.txt` with the dependencies
   - Create `.env` file with your API key

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   - The `.env` file is already configured with the provided API key
   - Or you can enter the API key directly in the Streamlit sidebar

5. **Run the application:**
   ```bash
   streamlit run app.py
   ```

6. **Open your browser:**
   - The app will automatically open at `http://localhost:8501`
   - If not, navigate to the URL shown in your terminal

## 📱 Usage Guide

1. **Enter Trip Details:**
   - Destination (e.g., "Paris", "Tokyo", "New York")
   - Total budget in USD ($100 - $5000)

2. **Select Preferences:**
   - Choose your interests (Museums, Nature, Food, etc.)
   - Select dietary preferences if applicable

3. **Generate Itinerary:**
   - Click "🚀 Generate Itinerary"
   - Watch as each agent works to create your plan

4. **Explore Results:**
   - **Itinerary Tab**: Complete 2-day schedule
   - **Attractions Tab**: Detailed attraction information
   - **Budget Tab**: Cost breakdown and allocation
   - **Food Tab**: Restaurant recommendations

## 🤖 Agent Responsibilities

### Explorer Agent 🔍
- Finds 8-10 top attractions and activities
- Provides opening hours, entry fees, and visit durations
- Ranks by popularity and uniqueness
- Considers user interests and weekend availability

### Budget Agent 💰
- Distributes budget across categories:
  - Accommodation (lodging costs)
  - Transportation (local travel)
  - Food & Dining (meals and drinks)
  - Activities (attraction fees)
  - Shopping & Miscellaneous
  - Emergency fund
- Provides realistic cost estimates
- Offers money-saving tips

### Food Agent 🍽️
- Recommends breakfast, lunch, and dinner spots
- Suggests local street food and snacks
- Highlights must-try local dishes
- Considers dietary restrictions
- Provides food etiquette tips

### Itinerary Agent 📅
- Creates detailed day-by-day schedules
- Optimizes travel routes and timing
- Balances activities with rest periods
- Ensures budget compliance
- Includes practical travel tips

## 🌟 Example Destinations

The application works for any destination, but here are some popular choices:

**Urban Adventures:**
- New York City, USA
- Paris, France
- Tokyo, Japan
- London, UK

**Beach Getaways:**
- Miami, Florida
- Barcelona, Spain
- Sydney, Australia

**Cultural Experiences:**
- Rome, Italy
- Bangkok, Thailand
- Istanbul, Turkey

## 🔧 Technical Details

- **Framework**: Streamlit for web interface
- **AI Model**: Google Gemini Flash Lite (free tier)
- **Architecture**: Multi-agent collaboration
- **Data**: Real-time AI-generated recommendations
- **Budget**: Optimized for $100-$5000 weekend trips

## 📞 Support

For questions or issues:
- Email: mukund.hs@cirruslabs.io

## 🏆 Competition Info

This application is designed for the **Cypher 2025 AI Weekend Travel Buddy Challenge**:
- **Level**: Intermediate
- **Focus**: Multi-agent AI collaboration
- **Goal**: Simplify weekend travel planning
- **Submission**: Up to 5 solutions per day

## 🚧 Future Enhancements

Potential improvements for production use:
- Weather integration
- Real-time pricing APIs
- Booking system integration
- Multi-language support
- Offline map downloads
- Social sharing features

---

**Happy Traveling! ✈️🌍**