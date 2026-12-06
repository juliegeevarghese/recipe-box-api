from app.extensions import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, nullable=False, unique=True)
    email = db.Column(db.String, nullable=False, unique=True)
    password_hash = db.Column(db.String, nullable=False)
    role = db.Column(db.String, nullable=False, server_default="user")
    recipes = db.relationship("Recipe", back_populates="owner") 

class Recipe(db.Model):
    __tablename__ = "recipes" 

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False, unique=True)
    ingredients = db.Column(db.String, nullable=False)
    instructions = db.Column(db.String, nullable=False, server_default="")
    is_public = db.Column(db.Integer, nullable=False, server_default="1")
    summary = db.Column(db.String, nullable=True) # 
    owner_id = db.Column(
    db.Integer,
    db.ForeignKey("user.id"),
    nullable=False,
    )
    owner = db.relationship("User", back_populates="recipes") 
    ratings = db.relationship("Rating", backref="recipe", lazy="dynamic")
    
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "ingredients": self.ingredients,
            "instructions": self.instructions,
            "is_public": self.is_public,
            "summary": self.summary,
            "owner_id": self.owner_id,
        }

class Rating(db.Model):
    __tablename__ = "ratings"

    id = db.Column(db.Integer, primary_key=True)
    score = db.Column(db.Integer, nullable=False)
    recipe_id = db.Column(
        db.Integer,
        db.ForeignKey("recipes.id"),
        nullable=False,
    )