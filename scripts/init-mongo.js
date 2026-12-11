// MongoDB initialization script for elk_monitoring database
db = db.getSiblingDB('elk_monitoring');

// Create user with readWrite permissions
db.createUser({
  user: 'elkuser',
  pwd: 'elkpass',
  roles: [
    {
      role: 'readWrite',
      db: 'elk_monitoring'
    }
  ]
});

print('User elkuser created for elk_monitoring database');
