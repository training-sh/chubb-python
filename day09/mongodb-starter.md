// List all databases
```
show dbs
```
// Create or switch to a database
```
use movielens
```
// Display the current database
```
db
```

// Create a collection
```
db.createCollection("ratings")
```
// List all collections
```
show collections
```

// Insert a document
```
db.ratings.insertOne({
    userId: 1,
    movieId: 101,
    rating: 4.5
})
```

// Fetch all documents
```
db.ratings.find()
```
// Fetch a specific document
```
db.ratings.find({ userId: 1 })
```
// Count documents
```
db.ratings.countDocuments()
```
// Delete a collection
```
db.ratings.drop()
```
// Delete the current database
```
db.dropDatabase()
```
