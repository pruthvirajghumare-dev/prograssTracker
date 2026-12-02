Progress Tracker

UI/UX Design Blueprint v1.0

Project: Progress Tracker
Document Version: 1.0
Status: Approved Design Specification
Platform: Android Application + Web Application

---

1. Project Design Vision

Progress Tracker is a premium productivity platform designed to help users manage tasks, habits, goals, calendar events, focus sessions, journals and productivity analytics.

The application will provide a modern, clean and professional interface inspired by premium desktop productivity applications.

Design Principles

- Premium and minimal interface.
- Dark theme as the default.
- Consistent design across Web and Android.
- Easy navigation and clear information hierarchy.
- Responsive layouts.
- Accessible controls and readable typography.
- Minimal and meaningful animations.
- Consistent colors, spacing and components.

---

2. Design System

2.1 Color Palette

Purpose| Color| Hex
Main Background| Deep Black| #08090D
Card Background| Charcoal| #191C24
Secondary Panel| Dark Grey| #222631
Primary Text| White| #FFFFFF
Secondary Text| Grey| #A1A1AA
Muted Text| Grey| #717784
Primary Accent| Teal| #20C5B5
Secondary Accent| Cyan| #22B8E6
Success| Green| #35C979
Information| Blue| #548BFA
Feature Accent| Purple| #A477F5
Warning| Orange| #F5A044

Teal is the primary accent color. Other accent colors are reserved for feature-specific indicators.

No green-based overall theme will be used.

2.2 Typography

Font Family: Inter

Element| Desktop| Android
Page Title| 28px| 24px
Section Heading| 20px| 18px
Card Title| 16px| 16px
Body Text| 14px| 14px
Labels| 12px| 12px
Small Text| 11px| 11px

2.3 Spacing and Corners

- Base spacing unit: 8px.
- Cards: 14px radius.
- Buttons: 8px radius.
- Input fields: 10px radius.
- Large panels: 18px radius.
- Modals: 16px radius.

2.4 Buttons

Primary Button

- Teal background.
- Dark text.
- Clear action label.

Secondary Button

- Charcoal background.
- White text.

Danger Button

- Red color treatment.

2.5 Themes

- Dark Theme: Default.
- Light Theme: Optional.
- Light Theme must preserve the same design language and visual hierarchy.

---

3. Responsive Design

Desktop

- Fixed sidebar.
- Expandable and collapsible navigation.
- Main content area with balanced widgets.
- Header with search, notifications and profile.
- Desktop-first dashboard layout.

Tablet

- Adaptive sidebar.
- Responsive card grid.
- Simplified navigation where required.

Android

- Bottom navigation.
- Compact cards.
- Floating Quick Add button.
- Mobile-friendly forms and controls.
- Touch-friendly interactions.

Both platforms must share the same visual language while respecting platform-specific layouts.

---

4. Main Navigation

Desktop Sidebar

1. Dashboard
2. Tasks
3. Habits
4. Goals
5. Calendar
6. Focus
7. Journal
8. Analytics
9. Notifications

Profile and Settings will appear at the bottom of the sidebar.

The sidebar will be expanded by default and support collapse/expand functionality.

Android Bottom Navigation

1. Home
2. Tasks
3. Habits
4. Calendar
5. More

The More screen will provide:

- Goals
- Focus
- Journal
- Analytics
- Notifications
- Settings

Profile will be accessible from the profile area.

---

5. Dashboard Design

Header

- Profile photo.
- User greeting.
- Current date and time.
- Search.
- Notifications.

Overview Cards

- Today's Tasks.
- Habits.
- Active Goals.
- Focus Time.

Dashboard Widget Arrangement

First Row

- Today's Tasks.
- Habit Tracker.

Second Row

- Active Goals.
- Focus Timer.

Lower Section

- Upcoming Activities / Calendar.
- Weekly Activity / Analytics.

Quick Add

Quick Add will open a popup containing:

- New Task.
- New Habit.
- New Goal.
- New Event.
- New Journal Entry.

Dashboard Information

- Overall progress.
- Task completion percentage.
- Habit streaks.
- Weekly activity.
- Upcoming deadlines.
- Daily productivity overview.

---

6. Tasks Module

Default View

Card View.

Optional Views

- Table/List View.
- Kanban View.

Task Card Information

- Title.
- Short description.
- Category.
- Priority.
- Due date and time.
- Status.
- Recurrence indicator.
- Quick Complete.
- Edit.
- More actions.

Create / Edit Task

Fields:

- Title (required).
- Description.
- Category.
- Priority: Low, Medium, High, Urgent.
- Start Date.
- Due Date.
- Due Time.
- Status: Pending, In Progress.
- Recurrence: None, Daily, Weekly, Monthly, Custom.
- Reminder.

Reminder Options

- At due time.
- 5 minutes before.
- 15 minutes before.
- 30 minutes before.
- 1 hour before.
- 1 day before.
- Custom date and time.
- None.

Filters

- Category.
- Priority.
- Status.
- Due Date.
- Recurring Tasks.

Sorting

- Due Date.
- Priority.
- Created Date.
- Alphabetical.

Recurrence Behaviour

Completing a recurring task must preserve its completion history and create the next occurrence according to its recurrence settings.

Android

- Compact task cards.
- Search and filters.
- Status filters: All, Pending, In Progress, Completed.
- Quick completion action.

---

7. Habits Module

Summary Cards

- Total Habits.
- Completed Today.
- Best Streak.

Main Sections

- Today's Habits.
- Weekly Activity.
- Habit Cards.
- Calendar View.

Habit Card Information

- Habit Name.
- Category.
- Frequency.
- Scheduled Days.
- Current Streak.
- Best Streak.
- Completion Percentage.
- Weekly Progress.
- Check-in.
- Edit/Delete.

Create / Edit Habit

Fields:

- Name.
- Description.
- Category: Health, Learning, Personal, Other.
- Frequency: Daily, Weekly, Custom.
- Scheduled Days.
- Target Count.
- Start Date.
- End Date.
- Color.
- Reminder.

Habit Behaviour

- Daily check-in.
- Prevent duplicate check-ins for the same date.
- Maintain check-in history.
- Calculate current and best streaks.
- Calculate completion percentage.
- Custom schedules count only selected days.
- Unscheduled days must not break streaks.

Calendar

Monthly habit activity calendar with completion indicators.

Android

Compact habit cards with quick check-in functionality.

---

8. Goals Module

Default View

Card View.

Optional View

List View.

Goal Card Information

- Title.
- Description.
- Goal Type.
- Category.
- Target Date.
- Progress Percentage.
- Milestones.
- Status.
- Edit/Delete.

Create / Edit Goal

Fields:

- Title.
- Description.
- Goal Type: Short Term, Long Term.
- Category.
- Start Date.
- Target Date.
- Multiple Milestones.
- Reminder.
- Initial Status.

Goal Progress

Support both:

- Manual progress updates.
- Milestone-based automatic progress.

Goal Status

- Not Started.
- In Progress.
- Completed.
- On Hold.
- Cancelled.

Reminder Options

- Specific date.
- Daily.
- Weekly.
- Target date.
- Custom.
- None.

Android

Compact goal cards with progress indicators.

---

9. Calendar Module

Desktop Views

- Monthly: Default.
- Weekly.
- Daily.

Calendar Activities

- Tasks.
- Deadlines.
- Habit Schedules.
- Goal Target Dates.
- Personal Events.
- Meetings.
- Reminders.
- Optional Focus Sessions.

Event Information

- Title.
- Description.
- Event Type.
- Start Date and Time.
- End Date and Time.
- Location.
- Reminder.

Event Types

- Personal.
- Meeting.
- Deadline.
- Other.

Calendar Interactions

- Color-coded event indicators.
- Multiple events per date.
- Click date to view events.
- Add Event.
- Edit/Delete Event.
- Today shortcut.
- Month navigation.

Android

- Compact monthly calendar.
- Date selection.
- Daily activity list.
- Add Event floating action button.

---

10. Focus Module

Timer Modes

- Focus: 25 minutes.
- Short Break: 5 minutes.
- Long Break: 15 minutes after four focus sessions.
- Custom Timer.

Main Interface

- Circular countdown.
- Current timer mode.
- Start.
- Pause.
- Resume.
- Reset.
- Session count.
- Daily Focus Time.
- Completed Sessions.

Task Selection

Users can select:

- An existing task.
- Focus Without Task.

History

Store:

- Session type.
- Planned duration.
- Actual duration.
- Session status.
- Start and end time.
- Selected task name where applicable.

Additional Features

- Sound settings.
- Notifications.
- Focus history.
- Daily focus statistics.

Android

Mobile-adapted timer interface.

---

11. Journal Module

Default View

Timeline.

Optional View

Card View.

Journal Card Information

- Title.
- Content Preview.
- Entry Type.
- Date and Time.
- Tags.
- Mood.
- Favourite Indicator.
- Edit/Delete.

Create / Edit Journal Entry

Fields:

- Title (optional).
- Content (required).
- Entry Type.
- Date and Time.
- Mood.
- Tags.
- Favourite.

Entry Types

- Daily Journal.
- Learning Note.
- Personal Note.
- Achievement.

Additional Features

- Automatic draft saving.
- Search by title and content.
- Filter by type.
- Filter by date.
- Filter by tags.
- Favourite filter.
- Sort newest/oldest.

Android

Timeline-based compact interface.

---

12. Analytics Module

Default View

Weekly Analytics.

Optional Periods

- Daily.
- Weekly.
- Monthly.

Summary Metrics

- Productivity Score.
- Tasks Completed.
- Tasks Pending.
- Habit Completion.
- Goal Progress.
- Focus Time.
- Focus Sessions.
- Best Performing Day.
- Previous Period Comparison.

Charts

- Task Completion.
- Habit Activity.
- Focus Time.
- Goal Progress.
- Productivity Trend.
- Category Activity.

Filters

- Today.
- Last 7 Days.
- Last 30 Days.
- This Week.
- This Month.
- Custom Date Range.

Comparison

Support comparison with the previous equivalent period.

Android

Vertical summary cards and mobile-friendly charts.

---

13. Notifications Module

Notification Sections

- Today.
- Yesterday.
- Earlier.

Filters

- All.
- Unread.
- Category.

Notification Categories

- Tasks.
- Habits.
- Goals.
- Calendar.
- Focus.
- System.

Actions

- Open related feature.
- Mark as Read.
- Mark as Unread.
- Mark All as Read.
- Delete.
- Clear All.

Notification Preferences

- In-App.
- Email.
- SMS.
- Push.
- Category-wise controls.
- Sound.
- Do Not Disturb.
- Daily Summary.

Android

Grouped notification list with category filters and swipe actions.

---

14. Profile Module

Profile Information

- Profile Photo.
- Full Name.
- Email.
- Mobile Number.
- Account Status.
- Account Created Date.

Profile Actions

- Edit Profile.
- Change Password.
- Logout.

Profile will be a separate screen from Settings.

---

15. Settings Module

Appearance

- Dark Theme.
- Light Theme.

Notifications

- Notification Preferences.
- Category Controls.
- Reminder Settings.
- Do Not Disturb.

Privacy and Security

- Password Management.
- Account Security.
- Account Management.

General

- Language: English, Marathi, Hindi.
- Timezone: Asia/Kolkata.

Data Management

- PDF Export.
- Excel Export.
- Backup.
- Restore.

Account

- Account Management.
- Logout.
- Account Deactivation.

Settings will be a separate screen from Profile.

---

16. Authentication Design

Welcome Screen

- Progress Tracker Branding.
- Introductory Information.
- Login.
- Create Account.

Registration

Fields:

- Full Name.
- Email.
- Mobile Number.
- Password.
- Confirm Password.
- Optional Profile Photo.

Verification

- Email OTP.
- SMS OTP.
- OTP Expiry.
- Resend OTP.
- Attempt Limits.

Account becomes Active only after both email and mobile verification.

Login

- Email or Mobile Number.
- Password.
- Show/Hide Password.
- Remember Me.
- Forgot Password.

Forgot Password

1. Choose verified email or mobile.
2. Verify OTP.
3. Enter new password.
4. Confirm new password.

Platform Consistency

Authentication flow must maintain consistent design on Web and Android.

---

17. Common UI States

Every applicable module must support:

Loading

Display a clear loading indicator.

Empty

Show a helpful empty state and relevant action.

Success

Display clear success feedback.

Error

Show understandable error messages.

Offline

Indicate network unavailability and provide suitable feedback.

---

18. Accessibility

- Readable text contrast.
- Keyboard navigation on Web.
- Screen-reader-friendly labels.
- Clear focus indicators.
- Touch-friendly Android controls.
- Consistent interaction patterns.
- Accessible error and success feedback.

---

19. Animation and Interaction

- Subtle transitions.
- Minimal animation.
- No excessive motion.
- Subtle accent glow where appropriate.
- Clear button and card interaction feedback.
- Consistent modal and popup behaviour.

---

20. Design Consistency Rules

1. Use the approved color palette.
2. Use Inter typography.
3. Maintain the approved spacing and corner radius.
4. Use Teal as the primary accent.
5. Keep Dark Theme as default.
6. Maintain consistent cards, buttons and input fields.
7. Adapt layouts for Desktop, Tablet and Android.
8. Do not introduce an unrelated visual theme.
9. Maintain accessibility.
10. Do not change approved design decisions without explicit approval.

---

21. Implementation Reference

The approved design will be implemented using the existing project technology stack:

Platform / Layer| Technology
Android| Java + XML
Web| HTML + CSS + JavaScript
Backend| Python + FastAPI
Database| MySQL
ORM| SQLAlchemy
Validation| Pydantic
API Communication| REST + JSON

The UI design must integrate with the existing approved database schema and backend architecture.

Any identified database feature gap must be reviewed separately before schema modification.

---

22. Approval and Version Control

Document: UI/UX Design Blueprint
Version: 1.0
Status: Approved Design Specification

This document records the approved UI/UX design decisions for Progress Tracker.

Future design changes must be reviewed and versioned instead of silently modifying the approved design system.

End of Document — Progress Tracker UI/UX Design Blueprint v1.0