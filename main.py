import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
import json
import time
from typing import Dict, List, Any
import re
import asyncio
import concurrent.futures
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Load environment variables
load_dotenv()

class TravelAgent:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash-lite')
    
    def generate_content(self, prompt: str) -> str:
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            st.error(f"Error generating content: {str(e)}")
            return ""
    
    def generate_content_stream(self, prompt: str):
        """Generate content with streaming"""
        try:
            response = self.model.generate_content(prompt, stream=True)
            return response
        except Exception as e:
            st.error(f"Error generating streaming content: {str(e)}")
            return None
    
    async def generate_content_async(self, prompt: str) -> str:
        """Async wrapper for generate_content"""
        loop = asyncio.get_event_loop()
        try:
            # Run the synchronous method in a thread pool
            response = await loop.run_in_executor(None, self.generate_content, prompt)
            return response
        except Exception as e:
            st.error(f"Error generating content async: {str(e)}")
            return ""

class ExplorerAgent(TravelAgent):
    def find_attractions(self, destination: str, interests: List[str] = None) -> Dict[str, Any]:
        interests_str = ", ".join(interests) if interests else "general sightseeing"
        
        prompt = f"""
        As an Explorer Agent, find the top 8-10 attractions and activities for {destination} for a 2-day weekend trip.
        User interests: {interests_str}
        
        For each attraction, provide:
        1. Name
        2. Brief description (2-3 sentences)
        3. Estimated visit duration
        4. Approximate entry fee (in USD)
        5. Best time to visit
        6. Popularity rating (1-5 stars)
        7. Uniqueness score (1-5 stars)
        8. Category (museum, park, restaurant, activity, etc.)
        
        Format your response as a JSON-like structure that can be easily parsed.
        Focus on attractions that are open on weekends and suitable for a 2-day itinerary.
        """
        
        response = self.generate_content(prompt)
        return self.parse_attractions_response(response)
    
    async def find_attractions_async(self, destination: str, interests: List[str] = None) -> Dict[str, Any]:
        interests_str = ", ".join(interests) if interests else "general sightseeing"
        
        prompt = f"""
        As an Explorer Agent, find the top 8-10 attractions and activities for {destination} for a 2-day weekend trip.
        User interests: {interests_str}
        
        For each attraction, provide:
        1. Name
        2. Brief description (2-3 sentences)
        3. Estimated visit duration
        4. Approximate entry fee (in USD)
        5. Best time to visit
        6. Popularity rating (1-5 stars)
        7. Uniqueness score (1-5 stars)
        8. Category (museum, park, restaurant, activity, etc.)
        
        Format your response as a JSON-like structure that can be easily parsed.
        Focus on attractions that are open on weekends and suitable for a 2-day itinerary.
        """
        
        response = await self.generate_content_async(prompt)
        return self.parse_attractions_response(response)
    
    def parse_attractions_response(self, response: str) -> Dict[str, Any]:
        # Simple parsing - in production, you'd want more robust JSON parsing
        attractions = []
        lines = response.split('\n')
        current_attraction = {}
        
        for line in lines:
            line = line.strip()
            if line.startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '10.')):
                if current_attraction:
                    attractions.append(current_attraction)
                current_attraction = {'name': line.split('.', 1)[1].strip()}
            elif 'description' in line.lower() or 'about' in line.lower():
                current_attraction['description'] = line
            elif 'duration' in line.lower():
                current_attraction['duration'] = line
            elif 'fee' in line.lower() or 'cost' in line.lower():
                current_attraction['cost'] = line
            elif 'time' in line.lower():
                current_attraction['best_time'] = line
        
        if current_attraction:
            attractions.append(current_attraction)
        
        return {'attractions': attractions, 'raw_response': response}

class BudgetAgent(TravelAgent):
    def create_budget_plan(self, total_budget: float, destination: str, duration: int = 2) -> Dict[str, Any]:
        prompt = f"""
        As a Budget Agent, create a detailed budget breakdown for a {duration}-day weekend trip to {destination} 
        with a total budget of ${total_budget}.
        
        Break down the budget into:
        1. Accommodation (% and amount)
        2. Transportation (local) (% and amount)
        3. Food & Dining (% and amount)
        4. Attractions & Activities (% and amount)
        5. Shopping & Miscellaneous (% and amount)
        6. Emergency fund (% and amount)
        
        Provide realistic cost estimates for {destination} and ensure the total adds up to ${total_budget}.
        Also suggest budget-saving tips specific to {destination}.
        
        Format your response clearly with exact dollar amounts.
        """
        
        response = self.generate_content(prompt)
        return self.parse_budget_response(response, total_budget)
    
    async def create_budget_plan_async(self, total_budget: float, destination: str, duration: int = 2) -> Dict[str, Any]:
        prompt = f"""
        As a Budget Agent, create a detailed budget breakdown for a {duration}-day weekend trip to {destination} 
        with a total budget of ${total_budget}.
        
        Break down the budget into:
        1. Accommodation (% and amount)
        2. Transportation (local) (% and amount)
        3. Food & Dining (% and amount)
        4. Attractions & Activities (% and amount)
        5. Shopping & Miscellaneous (% and amount)
        6. Emergency fund (% and amount)
        
        Provide realistic cost estimates for {destination} and ensure the total adds up to ${total_budget}.
        Also suggest budget-saving tips specific to {destination}.
        
        Format your response clearly with exact dollar amounts.
        """
        
        response = await self.generate_content_async(prompt)
        return self.parse_budget_response(response, total_budget)
    
    def parse_budget_response(self, response: str, total_budget: float) -> Dict[str, Any]:
        # Extract budget categories and amounts
        budget_breakdown = {
            'accommodation': 0,
            'transportation': 0,
            'food': 0,
            'activities': 0,
            'shopping': 0,
            'emergency': 0,
            'total': total_budget,
            'raw_response': response
        }
        
        # Simple regex parsing for dollar amounts
        amounts = re.findall(r'\$(\d+(?:\.\d{2})?)', response)
        if len(amounts) >= 6:
            budget_breakdown['accommodation'] = float(amounts[0])
            budget_breakdown['transportation'] = float(amounts[1])
            budget_breakdown['food'] = float(amounts[2])
            budget_breakdown['activities'] = float(amounts[3])
            budget_breakdown['shopping'] = float(amounts[4])
            budget_breakdown['emergency'] = float(amounts[5])
        
        return budget_breakdown

class WeatherAgent(TravelAgent):
    """New agent that can run in parallel with others"""
    async def get_weather_info_async(self, destination: str) -> Dict[str, Any]:
        prompt = f"""
        As a Weather Agent, provide weather information and clothing recommendations for a weekend trip to {destination}.
        
        Include:
        1. Typical weather patterns for the current season
        2. Temperature ranges (day/night)
        3. Precipitation likelihood
        4. What to pack clothing-wise
        5. Weather-related activity recommendations
        6. Best times of day for outdoor activities
        
        Provide practical advice for weekend travelers.
        """
        
        response = await self.generate_content_async(prompt)
        return {'weather_info': response, 'raw_response': response}

class FoodAgent(TravelAgent):
    def find_food_spots(self, destination: str, budget_per_day: float, dietary_preferences: List[str] = None) -> Dict[str, Any]:
        dietary_str = ", ".join(dietary_preferences) if dietary_preferences else "no specific restrictions"
        
        prompt = f"""
        As a Food Agent, recommend restaurants, cafes, and food experiences for a 2-day trip to {destination}.
        Daily food budget: ${budget_per_day}
        Dietary preferences: {dietary_str}
        
        Provide recommendations for:
        1. Breakfast spots (2-3 options)
        2. Lunch restaurants (2-3 options)  
        3. Dinner restaurants (2-3 options)
        4. Snacks & street food (2-3 options)
        5. Must-try local dishes
        6. Food experiences unique to {destination}
        
        For each recommendation, include:
        - Name and type of establishment
        - Signature dish or what they're famous for
        - Approximate price range
        - Location/area
        - Why it's special
        
        Also provide food tips and local food etiquette for {destination}.
        """
        
        response = self.generate_content(prompt)
        return {'recommendations': response, 'raw_response': response}
    
    async def find_food_spots_async(self, destination: str, budget_per_day: float, dietary_preferences: List[str] = None) -> Dict[str, Any]:
        dietary_str = ", ".join(dietary_preferences) if dietary_preferences else "no specific restrictions"
        
        prompt = f"""
        As a Food Agent, recommend restaurants, cafes, and food experiences for a 2-day trip to {destination}.
        Daily food budget: ${budget_per_day}
        Dietary preferences: {dietary_str}
        
        Provide recommendations for:
        1. Breakfast spots (2-3 options)
        2. Lunch restaurants (2-3 options)  
        3. Dinner restaurants (2-3 options)
        4. Snacks & street food (2-3 options)
        5. Must-try local dishes
        6. Food experiences unique to {destination}
        
        For each recommendation, include:
        - Name and type of establishment
        - Signature dish or what they're famous for
        - Approximate price range
        - Location/area
        - Why it's special
        
        Also provide food tips and local food etiquette for {destination}.
        """
        
        response = await self.generate_content_async(prompt)
        return {'recommendations': response, 'raw_response': response}

class ItineraryAgent(TravelAgent):
    def create_itinerary(self, destination: str, attractions: Dict, budget: Dict, food: Dict, weather: Dict = None) -> Dict[str, Any]:
        weather_info = weather.get('weather_info', 'No weather information available') if weather else 'No weather information available'
        
        prompt = f"""
        As an Itinerary Coordinator, create a detailed 2-day weekend itinerary for {destination} 
        using the following information:
        
        ATTRACTIONS DATA:
        {attractions.get('raw_response', '')[:1000]}...
        
        BUDGET DATA:
        Total Budget: ${budget.get('total', 0)}
        Activities Budget: ${budget.get('activities', 0)}
        Food Budget: ${budget.get('food', 0)}
        
        FOOD RECOMMENDATIONS:
        {food.get('recommendations', '')[:1000]}...
        
        WEATHER INFO:
        {weather_info[:500]}...
        
        Create a detailed day-by-day itinerary with:
        
        DAY 1:
        - Morning (9 AM - 12 PM): Activity + travel time
        - Lunch (12 PM - 1 PM): Restaurant recommendation
        - Afternoon (1 PM - 5 PM): Activity + travel time  
        - Evening (5 PM - 8 PM): Activity or relaxation
        - Dinner (8 PM - 10 PM): Restaurant recommendation
        
        DAY 2:
        - Morning (9 AM - 12 PM): Activity + travel time
        - Lunch (12 PM - 1 PM): Restaurant recommendation
        - Afternoon (1 PM - 5 PM): Activity + travel time
        - Evening (5 PM - 7 PM): Last activity or shopping
        
        For each activity, include:
        - Estimated cost
        - Duration
        - Transportation between locations
        - Pro tips
        - Weather considerations
        
        Ensure the itinerary stays within budget and flows logically geographically.
        """
        
        response = self.generate_content(prompt)
        return {'itinerary': response, 'raw_response': response}
    
    def create_itinerary_stream(self, destination: str, attractions: Dict, budget: Dict, food: Dict, weather: Dict = None):
        """Create itinerary with streaming response"""
        weather_info = weather.get('weather_info', 'No weather information available') if weather else 'No weather information available'
        
        prompt = f"""
        As an Itinerary Coordinator, create a detailed 2-day weekend itinerary for {destination} 
        using the following information:
        
        ATTRACTIONS DATA:
        {attractions.get('raw_response', '')[:1000]}...
        
        BUDGET DATA:
        Total Budget: ${budget.get('total', 0)}
        Activities Budget: ${budget.get('activities', 0)}
        Food Budget: ${budget.get('food', 0)}
        
        FOOD RECOMMENDATIONS:
        {food.get('recommendations', '')[:1000]}...
        
        WEATHER INFO:
        {weather_info[:500]}...
        
        Create a detailed day-by-day itinerary with:
        
        DAY 1:
        - Morning (9 AM - 12 PM): Activity + travel time
        - Lunch (12 PM - 1 PM): Restaurant recommendation
        - Afternoon (1 PM - 5 PM): Activity + travel time  
        - Evening (5 PM - 8 PM): Activity or relaxation
        - Dinner (8 PM - 10 PM): Restaurant recommendation
        
        DAY 2:
        - Morning (9 AM - 12 PM): Activity + travel time
        - Lunch (12 PM - 1 PM): Restaurant recommendation
        - Afternoon (1 PM - 5 PM): Activity + travel time
        - Evening (5 PM - 7 PM): Last activity or shopping
        
        For each activity, include:
        - Estimated cost
        - Duration
        - Transportation between locations
        - Pro tips
        - Weather considerations
        
        Ensure the itinerary stays within budget and flows logically geographically.
        """
        
        return self.generate_content_stream(prompt)

class ParallelTravelPlanner:
    def __init__(self, api_key: str):
        self.explorer = ExplorerAgent(api_key)
        self.budget_agent = BudgetAgent(api_key)
        self.food_agent = FoodAgent(api_key)
        self.weather_agent = WeatherAgent(api_key)
        self.itinerary_agent = ItineraryAgent(api_key)
    
    async def run_parallel_agents(self, destination: str, budget: float, interests: List[str], dietary_preferences: List[str]):
        """Run multiple agents in parallel where possible"""
        
        # Phase 1: Run independent agents in parallel
        st.write("🚀 **Phase 1**: Running Explorer, Budget, and Weather agents in parallel...")
        
        phase1_tasks = [
            self.explorer.find_attractions_async(destination, interests),
            self.budget_agent.create_budget_plan_async(budget, destination),
            self.weather_agent.get_weather_info_async(destination)
        ]
        
        # Execute Phase 1 in parallel
        phase1_results = await asyncio.gather(*phase1_tasks, return_exceptions=True)
        
        attractions, budget_plan, weather_info = phase1_results
        
        # Handle exceptions
        if isinstance(attractions, Exception):
            st.error(f"Explorer Agent error: {attractions}")
            attractions = {'attractions': [], 'raw_response': 'Error occurred'}
        
        if isinstance(budget_plan, Exception):
            st.error(f"Budget Agent error: {budget_plan}")
            budget_plan = {'food': budget/4, 'raw_response': 'Error occurred'}
        
        if isinstance(weather_info, Exception):
            st.error(f"Weather Agent error: {weather_info}")
            weather_info = {'weather_info': 'Weather info unavailable', 'raw_response': 'Error occurred'}
        
        st.success("✅ Phase 1 completed!")
        
        # Phase 2: Run Food Agent (depends on budget from Phase 1)
        st.write("🍽️ **Phase 2**: Running Food Agent...")
        food_budget_per_day = budget_plan.get('food', budget/4) / 2
        food_recommendations = await self.food_agent.find_food_spots_async(
            destination, food_budget_per_day, dietary_preferences
        )
        
        st.success("✅ Phase 2 completed!")
        
        # Phase 3: Create final itinerary with streaming
        st.write("📅 **Phase 3**: Creating final itinerary (streaming)...")
        
        # Create container for streaming itinerary
        itinerary_container = st.empty()
        
        # Start streaming
        stream_response = self.itinerary_agent.create_itinerary_stream(
            destination, attractions, budget_plan, food_recommendations, weather_info
        )
        
        # Collect streamed content
        full_itinerary = ""
        if stream_response:
            for chunk in stream_response:
                if chunk.text:
                    full_itinerary += chunk.text
                    # Update the display with accumulated content
                    with itinerary_container.container():
                        st.markdown("### 📋 Your Itinerary (Live Preview)")
                        st.write(full_itinerary)
                    # Small delay to make streaming visible
                    time.sleep(0.1)
        
        final_itinerary = {'itinerary': full_itinerary, 'raw_response': full_itinerary}
        
        st.success("✅ All phases completed!")
        
        return {
            'attractions': attractions,
            'budget_plan': budget_plan,
            'food_recommendations': food_recommendations,
            'weather_info': weather_info,
            'final_itinerary': final_itinerary
        }

def run_async_planner(planner, destination, budget, interests, dietary_preferences):
    """Wrapper to run async code in Streamlit"""
    try:
        # Create new event loop for this thread
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop.run_until_complete(
            planner.run_parallel_agents(destination, budget, interests, dietary_preferences)
        )
    except Exception as e:
        st.error(f"Error in async execution: {str(e)}")
        return None
    finally:
        loop.close()

def main():
    st.set_page_config(
        page_title="AI Weekend Travel Buddy - Parallel Edition",
        page_icon="✈️",
        layout="wide"
    )
    
    st.title("✈️ AI Weekend Travel Buddy")
    st.title("🚀 Parallel Multi-Agent Travel Planning Assistant")
    
    st.info("🔥 **NEW**: Agents now run in parallel for faster results!")
    
    # Sidebar for user inputs
    st.sidebar.header("Trip Details")
    
    # Get API key from environment or user input
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        api_key = st.sidebar.text_input("Enter Gemini API Key", type="password")
    
    if not api_key:
        st.error("Please provide a Gemini API key in the .env file or sidebar")
        return
    
    destination = st.sidebar.text_input("Destination", placeholder="e.g., Paris, Tokyo, New York")
    budget = st.sidebar.number_input("Total Budget (USD)", min_value=100, max_value=5000, value=500, step=50)
    
    # User preferences
    interests = st.sidebar.multiselect(
        "Interests",
        ["Museums", "Nature", "Food", "History", "Adventure", "Shopping", "Nightlife", "Art", "Architecture"]
    )
    
    dietary_preferences = st.sidebar.multiselect(
        "Dietary Preferences",
        ["Vegetarian", "Vegan", "Halal", "Kosher", "Gluten-free", "No allergies"]
    )
    
    if st.sidebar.button("🚀 Generate Parallel Itinerary", type="primary"):
        if not destination:
            st.error("Please enter a destination")
            return
        
        # Show execution phases
        st.header("🔄 Parallel Execution Progress")
        
        # Initialize planner
        planner = ParallelTravelPlanner(api_key)
        
        # Record start time
        start_time = time.time()
        
        try:
            # Run parallel planner
            results = run_async_planner(planner, destination, budget, interests, dietary_preferences)
            
            if results is None:
                st.error("Failed to generate itinerary")
                return
            
            # Record end time
            end_time = time.time()
            execution_time = end_time - start_time
            
            # Display results
            st.success(f"🎉 Your parallel AI Travel Buddy completed in {execution_time:.2f} seconds!")
            
            # Create tabs for different sections
            tab1, tab2, tab3, tab4, tab5 = st.tabs(["📅 Itinerary", "🎯 Attractions", "💰 Budget", "🍽️ Food", "🌤️ Weather"])
            
            with tab1:
                st.header("Your 2-Day Weekend Itinerary")
                st.write(results['final_itinerary']['itinerary'])
            
            with tab2:
                st.header("Attractions & Activities")
                st.write(results['attractions']['raw_response'])
            
            with tab3:
                st.header("Budget Breakdown")
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("Budget Allocation")
                    budget_data = {
                        'Accommodation': results['budget_plan'].get('accommodation', 0),
                        'Transportation': results['budget_plan'].get('transportation', 0),
                        'Food': results['budget_plan'].get('food', 0),
                        'Activities': results['budget_plan'].get('activities', 0),
                        'Shopping': results['budget_plan'].get('shopping', 0),
                        'Emergency': results['budget_plan'].get('emergency', 0)
                    }
                    
                    for category, amount in budget_data.items():
                        st.metric(category, f"${amount:.2f}")
                
                with col2:
                    st.subheader("Budget Details")
                    st.write(results['budget_plan']['raw_response'])
            
            with tab4:
                st.header("Food Recommendations")
                st.write(results['food_recommendations']['recommendations'])
            
            with tab5:
                st.header("Weather & Packing Info")
                st.write(results['weather_info']['weather_info'])
            
            # Performance metrics
            st.header("⚡ Performance Metrics")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Execution Time", f"{execution_time:.2f}s")
            with col2:
                st.metric("Agents Run in Parallel", "3 agents")
            with col3:
                st.metric("Total Phases", "3 phases")
            
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            st.write("Please try again or check your API key.")

if __name__ == "__main__":
    main()