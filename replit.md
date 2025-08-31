# Overview

EduWell is a Django-based educational platform that enables students to browse, enroll in, and complete online courses. The platform features course management, user authentication, progress tracking, and interactive quizzes. It's designed to provide a comprehensive learning experience with instructor-led courses, structured lessons, and assessment capabilities.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Backend Framework
- **Django 4.x**: Web framework providing MVC architecture, ORM, admin interface, and built-in authentication
- **SQLite**: Default database for development (configured to use dj_database_url for production flexibility)
- **Django Apps Structure**: Modular design with separate apps for accounts and courses functionality

## Application Structure
- **accounts app**: Handles user registration, authentication, profiles, and dashboard functionality
- **courses app**: Manages course catalog, lessons, enrollments, progress tracking, and quizzes
- **Main project (eduwell)**: Contains global settings, URL configuration, and WSGI setup

## Data Models
- **User Management**: Extended Django User model with UserProfile for additional user data
- **Course Structure**: Course → Lesson hierarchy with order-based lesson organization
- **Learning Progress**: Enrollment and Progress models track student advancement
- **Assessment System**: Quiz, Question, Answer, and QuizAttempt models for interactive testing

## Authentication & Authorization
- **Django Authentication**: Built-in user management with custom registration forms
- **Profile Extension**: OneToOne relationship extending User model with profile data
- **Signal-based Profile Creation**: Automatic profile creation on user registration
- **Login Required Decorators**: Protected views for authenticated content

## Frontend Architecture
- **Django Templates**: Server-side rendering with template inheritance
- **Bootstrap 5**: Dark theme CSS framework for responsive UI
- **Font Awesome**: Icon library for consistent visual elements
- **Custom CSS/JS**: Additional styling and interactive features

## URL Structure
- **Hierarchical Routing**: Clean URL patterns with slug-based course identification
- **RESTful Patterns**: Resource-based URLs for courses, lessons, and quizzes
- **Nested Resources**: Course-specific lesson and quiz URLs maintaining context

## File Organization
- **Static Files**: CSS, JavaScript, and media files served from static directory
- **Template Structure**: Base template with block inheritance for consistent layout
- **App-specific Templates**: Organized by functionality (accounts/, courses/)

# External Dependencies

## Core Framework
- **Django**: Web framework with ORM, authentication, and admin interface
- **dj-database-url**: Database configuration from environment variables

## Frontend Libraries
- **Bootstrap 5**: CSS framework with dark theme support
- **Font Awesome**: Icon library for UI elements
- **Bootstrap JavaScript**: Interactive components and utilities

## Development Tools
- **SQLite**: Local development database
- **Django Admin**: Built-in administrative interface
- **Django Static Files**: Asset management and serving

## Deployment Configuration
- **WSGI**: Web server gateway interface for production deployment
- **Environment Variables**: Configuration through SESSION_SECRET and database settings
- **Debug Mode**: Development-friendly error reporting and static file serving