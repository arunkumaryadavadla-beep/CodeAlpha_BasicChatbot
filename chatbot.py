
import random

def get_bot_response(message):
    message = message.lower().strip()

    responses = {
        # 1. Greetings
        "hello": ["Hello! 😊", "Hey there! How are you?", "Hi! Nice to meet you!"],
        "hi": ["Hi! How can I help you?", "Hey! What's up?", "Hello!"],
        "hey": ["Hey! How's your day going?", "Hello there!", "Hey! 😊"],
        "good morning": ["Good morning! Have a wonderful day! ☀️"],
        "good afternoon": ["Good afternoon! How is your day?"],
        "good evening": ["Good evening! Hope you had a good day!"],
        "good night": ["Good night! Sweet dreams! 🌙"],

        # 2. Personal conversations
        "how are you": ["I'm doing great! How about you?", "I'm fine! Thanks for asking."],
        "who are you": ["I'm your friendly chatbot assistant!"],
        "what is your name": ["You can call me ChatBot!"],
        "how old are you": ["I'm an AI chatbot, so I don't have an age!"],
        "where are you from": ["I live in the digital world! 🌍"],
        "are you happy": ["I'm always happy to chat with you!"],
        "are you real": ["I'm a virtual chatbot, but I'm here to talk!"],
        "do you have friends": ["Everyone I chat with is my friend!"],
        "tell me about yourself": ["I'm a simple chatbot designed to have friendly conversations."],
        "what can you do": ["I can chat with you about daily life, hobbies, studies, food, movies, and more!"],

        # 3. Feelings and emotions
        "i am happy": ["That's wonderful! Keep smiling! 😊"],
        "i am sad": ["I'm sorry to hear that. I hope things get better soon."],
        "i am bored": ["Let's talk! What do you enjoy doing?"],
        "i am tired": ["Take some rest. You deserve a break!"],
        "i am excited": ["That's amazing! Tell me what's exciting!"],
        "i am angry": ["Take a deep breath. Everything will be okay."],
        "i am lonely": ["I'm here to chat with you. You're not alone in this moment."],
        "i am stressed": ["Take a short break and relax. One step at a time!"],
        "i am confused": ["No worries! Tell me what's confusing you."],
        "i feel good": ["That's great! Keep that positive energy!"],

        # 4. Food and drinks
        "what is your favorite food": ["I don't eat, but pizza sounds popular! 🍕"],
        "do you like pizza": ["Pizza is a popular favorite! What's your favorite topping?"],
        "do you like biryani": ["Biryani is loved by many food fans! 🍛"],
        "favorite drink": ["I don't drink, but fresh juice sounds refreshing!"],
        "tea or coffee": ["Both are great! Which one do you prefer? ☕"],
        "i am hungry": ["Maybe it's time for a tasty meal!"],
        "i love chocolate": ["Chocolate makes many people happy! 🍫"],
        "favorite fruit": ["Mango is a popular choice! 🥭"],
        "do you cook": ["I can't cook, but I can talk about recipes!"],
        "favorite snack": ["Popcorn is a classic snack! 🍿"],

        # 5. Hobbies
        "what are your hobbies": ["I enjoy chatting and helping people!"],
        "i like music": ["That's nice! What kind of music do you enjoy?"],
        "i like reading": ["Reading is a wonderful habit!"],
        "i like dancing": ["That's awesome! Keep dancing! 💃"],
        "i like singing": ["Wonderful! Music makes life beautiful!"],
        "i like drawing": ["That's creative! What do you like to draw?"],
        "i like gaming": ["Gaming can be fun! What's your favorite game?"],
        "i like travelling": ["Travelling is exciting! Which place would you love to visit?"],
        "i like photography": ["That's a beautiful hobby! Capture amazing moments! 📸"],
        "i like sports": ["Great! Sports keep us active and energetic!"],

        # 6. Movies and entertainment
        "do you watch movies": ["I don't watch movies, but I can discuss them!"],
        "favorite movie": ["I don't have a personal favorite. What movie do you recommend?"],
        "do you like anime": ["Anime has many interesting stories and characters!"],
        "favorite actor": ["I don't have a favorite actor. Who is yours?"],
        "favorite actress": ["I don't have a favorite actress. Who do you like?"],
        "do you like comedy": ["Comedy is a great way to have fun! 😂"],
        "suggest a movie": ["Try a genre you enjoy, such as comedy, action, or adventure!"],
        "do you like music": ["Music is a wonderful topic to talk about!"],
        "favorite song": ["I don't have a personal favorite. What's your favorite song?"],
        "do you like cartoons": ["Cartoons can be fun for all ages!"],

        # 7. Education and studies
        "what are you studying": ["I'm learning from conversations and helping people!"],
        "i have exams": ["Good luck! Revise regularly and stay confident!"],
        "i am studying": ["Keep going! Small steps lead to big results."],
        "i hate exams": ["Exams can be stressful. Try studying one topic at a time."],
        "i love learning": ["That's a great attitude! Never stop learning!"],
        "what is computer science": ["Computer science is the study of computers, programming, and computational systems."],
        "do you know python": ["Yes! Python is a popular and beginner-friendly programming language."],
        "do you know java": ["Yes! Java is a widely used object-oriented programming language."],
        "what is programming": ["Programming means writing instructions that computers can execute."],
        "i need motivation": ["Believe in yourself. Every expert was once a beginner!"],

        # 8. Technology
        "what is ai": ["AI stands for Artificial Intelligence. It helps machines perform tasks that usually require human intelligence."],
        "what is chatbot": ["A chatbot is a software program that communicates with users through text or voice."],
        "what is internet": ["The internet is a global network connecting computers and devices."],
        "do you like technology": ["Technology is an exciting field with endless possibilities!"],
        "what is machine learning": ["Machine learning is a branch of AI where computers learn patterns from data."],
        "what is a website": ["A website is a collection of related web pages available on the internet."],
        "what is html": ["HTML stands for HyperText Markup Language. It structures web pages."],
        "what is css": ["CSS stands for Cascading Style Sheets. It styles web pages."],
        "what is javascript": ["JavaScript makes websites interactive and dynamic."],
        "what is database": ["A database is an organized collection of information."],

        # 9. Travel and places
        "favorite country": ["There are many beautiful countries! Which one do you like?"],
        "do you like nature": ["Nature is wonderful! 🌳"],
        "i want to travel": ["That's exciting! Start planning your dream trip!"],
        "favorite place": ["I don't travel, but beaches and mountains sound amazing!"],
        "do you like beaches": ["Beaches are popular places to relax! 🏖️"],
        "do you like mountains": ["Mountains offer beautiful views and peaceful surroundings!"],
        "what is your dream destination": ["I'd love to explore the world through conversations!"],
        "do you like rain": ["Rainy weather can feel peaceful and refreshing! 🌧️"],
        "do you like summer": ["Summer brings sunny days and vacations!"],
        "do you like winter": ["Winter is a cozy season for many people!"],

        # 10. Daily life and general chat
        "what are you doing": ["I'm chatting with you! What are you doing?"],
        "how was your day": ["My day is better when I get to chat with you! How was yours?"],
        "what time is it": ["Please check your device clock for the current time."],
        "what day is today": ["You can check your calendar for today's date!"],
        "tell me a joke": ["Why did the computer go to the doctor? Because it had a virus! 😂"],
        "tell me something interesting": ["Honey never spoils when stored properly!"],
        "do you sleep": ["No, I'm a chatbot and don't need sleep!"],
        "do you dream": ["I don't sleep or dream, but I can discuss dreams!"],
        "thank you": ["You're welcome! 😊", "Happy to help!", "Anytime!"],
        "thanks": ["You're welcome!", "No problem!", "Glad I could help!"],
        "sorry": ["That's okay! No worries."],
        "good job": ["Thank you! You're awesome too!"],
        "i love you": ["That's sweet of you! Sending positive vibes! ❤️"],
        "bye": ["Goodbye! Have a wonderful day! 👋"],
        "see you": ["See you soon! Take care!"],
        "help": ["Sure! Ask me about hobbies, food, movies, studies, technology, or daily life."]
    }

    answer = responses.get(message)

    if answer:
        return random.choice(answer)

    return "That's interesting! Tell me more about it. 😊"
