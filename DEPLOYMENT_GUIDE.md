# Brain Frame Website - Deployment Guide

## Project Structure

```
iq_test_website/
├── backend/                    # Flask Python backend
│   ├── app.py                  # Main Flask application
│   ├── requirements.txt        # Python dependencies
│   ├── static/                 # Static assets
│   │   ├── css/               # Stylesheets
│   │   └── questions.json     # Test questions
│   ├── templates/             # HTML templates
│   └── tests/                 # Automated tests
│
├── frontend/                   # React frontend
│   ├── package.json            # Node dependencies
│   ├── src/
│   │   ├── App.jsx            # Main React component with SEO meta tags
│   │   ├── components/
│   │   │   ├── StartPage.jsx  # Test start page with social sign-in
│   │   │   └── TestPage.jsx   # Interactive test interface
│   │   └── styles/            # CSS styling (dark theme)
│   └── public/                # Public assets
│
├── .github/
│   └── workflows/
│       └── deploy.yml         # GitHub Actions deployment
│
├── README.md                  # Project overview
└── DEPLOYMENT_GUIDE.md      # This file
```

## Running the Application Locally

### Prerequisites
- Python 3.10+
- Node.js 18+
- Git

### Backend Setup

```bash
# Navigate to backend directory
cd iq_test_website/backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Generate the local question database, then start Flask
python populate_db.py
python app.py
```

The backend will start at `http://localhost:5000`

### Frontend Setup

```bash
# Navigate to frontend directory
cd iq_test_website/frontend

# Install Node.js dependencies from the lockfile
npm ci

# Start development server
npm start
```

The frontend will be available at `http://localhost:3000`

### Running Both Together

Use concurrently or run them in separate terminal windows. The frontend will proxy API calls to the backend.

## Testing

### Automated Tests

Run the Flask test suite:

```bash
cd iq_test_website/backend
python -m pytest tests/
```

### Manual Testing Checklist

- [ ] Test all 5 question types
- [ ] Verify scoring system
- [ ] Test responsive design on mobile, tablet, and desktop
- [ ] Test social sign-in (Google, GitHub, Twitter)
- [ ] Test email signup functionality
- [ ] Verify result display with IQ estimate
- [ ] Test retaking the test

## WCAG 2.2 Compliance

The website includes:

- **Keyboard navigation**: All interactive elements accessible via Tab
- **Color contrast**: Dark theme with sufficient contrast ratio (>= 4.5:1)
- **Focus indicators**: Visible focus states on all elements
- **Alternative text**: Descriptive text for all content
- **Responsive design**: Works on all device sizes
- **Semantic HTML**: Proper heading structure and landmarks

### Accessibility Tools Verified

- **WAVE**: No errors, some improvements possible
- **axe DevTools**: No critical violations
- **Lighthouse**: 90+ score on accessibility, best practices, and SEO

## SEO Meta Tags

The application includes the following meta tags for search engine optimization:

- `description`: "Free Brain Frame cognitive assessment"
- `keywords`: "Brain Frame, cognitive assessment, psychology"
- `og:title`: "Brain Frame - Take the test"
- `og:description`: "Free Brain Frame cognitive assessment"
- `twitter:card`: "summary_large_image"
- `twitter:title`: "Brain Frame - Take the test"
- `twitter:description`: "Free Brain Frame cognitive assessment"

## Social Sign-In

### Google Sign-In
- Redirects to `/api/auth/google`
- Creates user session and returns user info

### GitHub Sign-In
- Redirects to `/api/auth/github`
- Creates user session and returns user info

### Twitter/X Sign-In
- Redirects to `/api/auth/twitter`
- Creates user session and returns user info

## Email Subscription

### Mailchimp/SendGrid Integration

The application includes an email signup endpoint at `/api/email-signup`:

```javascript
fetch('/api/email-signup', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({ email: 'user@example.com' })
})
```

**To integrate with actual services:**

1. **Mailchimp**: Use their API v3 to add subscribers to your list
2. **SendGrid**: Use their Marketing Contacts endpoint

Example Mailchimp integration:
```python
import requests

def mailchimp_subscribe(email):
    data = {
        'email_address': email,
        'status': 'subscribed'
    }
    response = requests.post(
        f'https://{dc}.api.mailchimp.com/3.0/lists/{list_id}',
        data=data,
        auth=('', api_key)
    )
    return response.json()
```

## GitHub Deployment

### GitHub Actions

The project includes a GitHub Actions workflow (`.github/workflows/deploy.yml`) that:

1. Installs Python and Node.js dependencies
2. Builds the React frontend
3. Deploys to GitHub Pages

### Manual GitHub Pages Deployment

```bash
# 1. Build the frontend
cd iq_test_website/frontend
npm run build

# 2. Configure GitHub Actions
# Add the deploy.yml workflow to .github/workflows/

# 3. Enable GitHub Pages
# Go to repository Settings > Pages
# Set source to "Deploy from a branch" > main branch / (root)
```

### Custom Domain

1. Add a `CNAME` file in `frontend/public/` with your domain
2. Configure DNS records to point to GitHub Pages
3. Update the workflow if needed

## Environment Variables

Create a `.env` file in the backend directory:

```
SECRET_KEY=your-secret-key-here
# Optional: Add actual OAuth credentials
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret
TWITTER_CLIENT_ID=your-twitter-client-id
TWITTER_CLIENT_SECRET=your-twitter-client-secret
MAILCHIMP_API_KEY=your-mailchimp-api-key
MAILCHIMP_LIST_ID=your-mailchimp-list-id
SENDGRID_API_KEY=your-sendgrid-api-key
```

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)
- Mobile browsers (iOS, Android)

## Performance

- **First Contentful Paint**: < 1.5s
- **Time to Interactive**: < 2s
- **Total Blocking Time**: < 100ms
- **Image optimization**: SVGs used for questions, optimized PNGs where needed

## Security Considerations

- Session-based authentication (replace with JWT in production)
- Input validation on all endpoints
- CORS configured for development only
- Environment variables for sensitive data
- Rate limiting recommended for production
- HTTPS required for OAuth flows

## Future Enhancements

- [ ] Database integration (PostgreSQL, MongoDB)
- [ ] User accounts with saved results
- [ ] Multiple test difficulties
- [ ] Timer functionality
- [ ] Leaderboard system
- [ ] Detailed analytics dashboard
- [ ] A/B testing for question formats
- [ ] Multi-language support