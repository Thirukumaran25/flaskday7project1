from flask import Flask, request
from flask_restful import Resource, Api, abort

app = Flask(__name__)
api = Api(app)


users = {}
current_id = 1

def get_user_or_404(user_id):
    """
    Aborts with a 404 error if the user_id is not found.
    """
    if user_id not in users:
        abort(404, message=f"User {user_id} doesn't exist")
    return users[user_id]


class UserList(Resource):
    def get(self):
        """
        Returns a list of all users.
        """
        return list(users.values()), 200

    def post(self):
        """
        Creates a new user.
        """
        global current_id
        data = request.get_json()
        if not data or not data.get("name") or not data.get("email"):
            abort(400, message="Name and Email are required")
        
        # Check for duplicate email
        for user in users.values():
            if user["email"] == data["email"]:
                abort(409, message="An account with this email already exists.")
        
        user = {
            "id": current_id,
            "name": data["name"],
            "email": data["email"]
        }
        users[current_id] = user
        current_id += 1
        return user, 201


class User(Resource):
    def get(self, id):
        """
        Fetches a single user by ID.
        """
        user = get_user_or_404(id)
        return user, 200

    def put(self, id):
        """
        Updates an existing user.
        """
        user = get_user_or_404(id)
        data = request.get_json()
        
        # Check for duplicate email on update
        if "email" in data:
            for user_id, u in users.items():
                if u["email"] == data["email"] and user_id != id:
                    abort(409, message="An account with this email already exists.")

        user["name"] = data.get("name", user["name"])
        user["email"] = data.get("email", user["email"])
        return user, 200

    def delete(self, id):
        """
        Deletes a user.
        """
        get_user_or_404(id)
        del users[id]
        return {"message": f"User {id} deleted"}, 200


api.add_resource(UserList, "/users")
api.add_resource(User, "/users/<int:id>")

# A root route to prevent a 404 error on the homepage
@app.route("/")
def index():
    return "Welcome to the User Profile API! Use the /users endpoint to access user data."

if __name__ == "__main__":
    app.run(debug=True)