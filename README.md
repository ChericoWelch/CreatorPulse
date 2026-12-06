**CreatorPulse**

A social media platform designed for artists and content creators

**Overview**
  CreatorPulse is a social media platform designed to give creators a place to share their work, connect with others, and discover new creative possibilites.
The goal is to provide a community-focused environment where creativity and collaboration is encouraged. The platform prioritizes human creativity and provides a safe space where creators can share their work without
AI geerated content being the focus.

**Features**

**Currently Implemented**
- Account Registration
- User login/out
- Password hashing for account security
- Database integration using SQLite
- Create posts with text and images
- Retrieve and display publish posts
- main feed displaying usernames, posts, and uploaded images

**Planned Features**
- User profile pages
- Account Settings
- Search functionality
- Notifications
- Private messaging
- Like, follow, and comment functionality
- improved feed customizations

**Technology used**

HTML5, CSS, Bootstrap 5, JavaScript, Python, Flask, and SQLite.

**Installation**

**Requirements**
- Python 3.11 or later
- Flask
- SQLite

**Setup**
1. Clone the repository
2. Navigate to the project folder
3. Install the required Python Packages
   - pip install python
   - pip install flask
   - pip install werkzeug
     
4. Once everything is installed, navigate to the python app.py file. You will run this as this is the development server used. Open up your browser and navigate to http://127.0.0.1:5000
This is what the website is ran off of as the database is stored locally to your machine.

**Database**

  CreatorPulse uses SQLite to store application data. Currently the Database only supports user accounts and posts. Post records contain information such as the author, text content, and uploaded image path.
Images are stored in the applications static uploads directory already on your machine. Anytime you create a post all images posted will go to that folder.

**Future Development**

Creator Pulse is in ongoing development project. This was created for my senior project for my degree. Future improvements will focus on expanding features and improving user experience.

**Author**

Developed by Cherico
