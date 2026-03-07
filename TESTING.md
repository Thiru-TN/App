# Testing Checklist

## Backend Tests

### Setup
```bash
cd backend
pip install -r requirements.txt
pytest
```

### Authentication ✓
- [x] Register with valid data
- [x] Register with existing username (should fail)
- [x] Login with correct credentials
- [x] Login with wrong password (should fail)
- [x] Access protected endpoint with token
- [x] Access protected without token (should fail)

### News Feed ✓
- [x] Home feed returns recommended, regional, and latest sections
- [x] Top news with today filter
- [x] Top news with week filter
- [x] Top news with month filter
- [x] Top news with category filter
- [x] Search articles by keyword
- [x] Search with category filter
- [x] Saved articles list
- [x] Liked articles list

### Interactions ✓
- [x] Like article
- [x] Save article
- [x] Mark as not interested
- [x] Click tracking with time spent
- [x] Undo interaction
- [x] Check if interaction exists
- [x] Invalid interaction type (should fail)

### RSS Ingestion ✓
- [x] Parse feed entry
- [x] Clean HTML from content
- [x] Normalize URLs (remove tracking params)
- [x] Calculate text similarity
- [x] Save article to database
- [x] Detect duplicate articles
- [x] Check if article exists

## Frontend Manual Testing

### Authentication
- [ ] Register with valid data
- [ ] Register with existing username (should show error)
- [ ] Login with correct credentials
- [ ] Login with wrong password (should show error)
- [ ] Auto-login on app restart
- [ ] Logout clears session

### Home Feed
- [ ] Recommended section shows personalized articles
- [ ] Regional section shows articles from user's region
- [ ] Latest section shows recent articles
- [ ] Pull to refresh reloads feed
- [ ] Infinite scroll loads more articles
- [ ] Loading skeletons show while fetching
- [ ] Error state shows retry button

### Interactions
- [ ] Like button toggles state
- [ ] Save button toggles state
- [ ] Not interested removes article from feed
- [ ] Undo toast appears for not interested
- [ ] Undo restores article
- [ ] Share button copies link (web)
- [ ] Share button opens native sheet (mobile)
- [ ] Interaction states persist across app restarts

### Top News
- [ ] Today filter shows today's articles
- [ ] Week filter shows this week's articles
- [ ] Month filter shows this month's articles
- [ ] Category filter works correctly
- [ ] Articles show ranking scores
- [ ] Pull to refresh works
- [ ] Infinite scroll works

### Profile
- [ ] Change region updates feed
- [ ] Change language updates feed
- [ ] Change categories updates recommendations
- [ ] Change theme applies immediately
- [ ] Change accent color applies immediately
- [ ] Hidden articles list shows excluded items
- [ ] Restore from hidden works
- [ ] Interest dashboard shows category weights
- [ ] Logout redirects to login
- [ ] Delete account works

### Search
- [ ] Search by keyword returns results
- [ ] Search with category filter works
- [ ] Empty state shows when no results
- [ ] Recent searches saved (optional)
- [ ] Search debounce works (doesn't search on every keystroke)

### Edge Cases
- [ ] No internet shows appropriate error
- [ ] Server error shows retry option
- [ ] Very long article titles handled gracefully
- [ ] Very long usernames handled
- [ ] Special characters in search handled
- [ ] Empty feed states show helpful messages
- [ ] Loading states don't block UI
- [ ] Multiple rapid interactions handled correctly

## Performance Tests
- [ ] Home feed loads in < 2 seconds
- [ ] Search results appear in < 1 second
- [ ] Interactions respond immediately (optimistic updates)
- [ ] Images load progressively
- [ ] App remains responsive during background tasks
- [ ] Memory usage stays reasonable

## Accessibility Tests
- [ ] Screen reader can navigate all screens
- [ ] All interactive elements have labels
- [ ] Color contrast meets WCAG standards
- [ ] Font sizes are readable
- [ ] Touch targets are at least 44x44 points

## Cross-Platform Tests
- [ ] Works on Android
- [ ] Works on iOS
- [ ] Works on Web (Chrome)
- [ ] Works on Web (Firefox)
- [ ] Works on Web (Safari)
- [ ] Responsive design works on different screen sizes
