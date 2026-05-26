#!/bin/bash
# Test the email API

echo "=== Testing Email API ==="

# Get auth token
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/accounts/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"password"}' | grep -o '"access":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
  echo "Failed to get auth token"
  exit 1
fi

echo "Got auth token: ${TOKEN:0:20}..."

# Create an email
echo ""
echo "--- Creating Email Draft ---"
EMAIL_ID=$(curl -s -X POST http://localhost:8000/api/v1/emails/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "recipient_email": "user@example.com",
    "recipient_name": "John Doe",
    "subject": "Welcome to TaskFlow",
    "body": "Welcome to our platform!"
  }' | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)

echo "Created email ID: $EMAIL_ID"

# Get email details
echo ""
echo "--- Getting Email Details ---"
curl -s -X GET http://localhost:8000/api/v1/emails/$EMAIL_ID/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" | python -m json.tool

# Send email
echo ""
echo "--- Sending Email ---"
curl -s -X POST http://localhost:8000/api/v1/emails/$EMAIL_ID/send/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" | python -m json.tool

# Get updated status
echo ""
echo "--- Getting Updated Status ---"
sleep 2
curl -s -X GET http://localhost:8000/api/v1/emails/$EMAIL_ID/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" | python -m json.tool

# Get stats
echo ""
echo "--- Getting Email Stats ---"
curl -s -X GET http://localhost:8000/api/v1/emails/stats/ \
  -H "Authorization: Bearer $TOKEN" | python -m json.tool

echo ""
echo "=== Test Complete ==="
