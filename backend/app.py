from flask import Flask, jsonify, request
from flask_cors import CORS

from services.neo4j_service import Neo4jService
from config import API_PORT, CORS_ORIGINS


app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": CORS_ORIGINS}})
neo4j_service = Neo4jService()


@app.route("/", strict_slashes=False)
@app.route("/home", strict_slashes=False)
def root():
    return jsonify(
        {
            "message": "API Recommendation System is running",
            "endpoints": [
                "/api/health",
                "/api/top-places?limit=10",
                "/api/recommend/<user_id>?k=5&limit=5",
                "/api/search?q=<query>&type=<city|province|place|package|all>&limit=20",
                "/api/communities?algorithm=<louvain|label_propagation>&limit=20",
            ],
        }
    )


@app.route("/api/health", strict_slashes=False)
def health_check():
    return jsonify({"status": "ok"})


@app.route("/api/top-places", strict_slashes=False)
def get_top_places():
    try:
        limit = int(request.args.get("limit", 10))
        return jsonify(neo4j_service.get_top_places(limit))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/recommend/<user_id>", strict_slashes=False)
def get_recommend(user_id: str):
    try:
        limit_similar = int(request.args.get("k", 5))
        limit_rec = int(request.args.get("limit", 5))
        return jsonify(
            neo4j_service.recommend_for_user(user_id, limit_similar, limit_rec)
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/search", strict_slashes=False)
def search_places():
    try:
        query = request.args.get("q", "")
        search_type = request.args.get("type", "all")
        limit = int(request.args.get("limit", 20))
        
        if not query:
            return jsonify({"error": "Query parameter 'q' is required"}), 400
        
        if search_type not in ["city", "province", "place", "package", "all"]:
            return jsonify({"error": "Invalid search type. Must be one of: city, province, place, package, all"}), 400
        
        results = neo4j_service.search_places_flexible(query, search_type, limit)
        return jsonify({
            "query": query,
            "type": search_type,
            "results": results,
            "count": len(results)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/communities", strict_slashes=False)
def get_communities():
    try:
        algorithm = request.args.get("algorithm", "louvain")
        limit = int(request.args.get("limit", 20))
        
        if algorithm not in ["louvain", "label_propagation"]:
            return jsonify({"error": "Invalid algorithm. Must be one of: louvain, label_propagation"}), 400
        
        results = neo4j_service.get_community_detection(algorithm, limit)
        return jsonify({
            "algorithm": algorithm,
            "communities": results,
            "count": len(results)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/popular-recommendations", strict_slashes=False)
def get_popular_recommendations():
    try:
        limit = int(request.args.get("limit", 10))
        results = neo4j_service.get_popular_recommendations(limit)
        return jsonify({
            "recommendations": results,
            "count": len(results)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/search-ranked", strict_slashes=False)
def search_ranked():
    try:
        q = request.args.get("q", "")
        limit = int(request.args.get("limit", 30))
        return jsonify({
            "query": q,
            "results": neo4j_service.search_places_ranked(q, limit)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/popular-searches", strict_slashes=False)
def get_popular_searches():
    try:
        limit = int(request.args.get("limit", 4))
        results = neo4j_service.get_popular_searches(limit)
        return jsonify({
            "popular_searches": results,
            "count": {
                "provinces": len(results.get("provinces", [])),
                "cities": len(results.get("cities", [])),
                "packages": len(results.get("packages", []))
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/city-coordinates", strict_slashes=False)
def get_city_coordinates():
    try:
        city_name = request.args.get("city", "")
        if not city_name:
            return jsonify({"error": "City name is required"}), 400
        
        coordinates = neo4j_service.get_city_coordinates(city_name)
        return jsonify({
            "city": coordinates["name"],
            "coordinates": {
                "lat": coordinates["lat"],
                "lng": coordinates["lng"]
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/cities", strict_slashes=False)
def list_cities():
    try:
        q = request.args.get("q", "")
        limit = int(request.args.get("limit", 100))
        return jsonify(neo4j_service.list_cities(q, limit))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/provinces", strict_slashes=False)
def list_provinces():
    try:
        q = request.args.get("q", "")
        limit = int(request.args.get("limit", 100))
        return jsonify(neo4j_service.list_provinces(q, limit))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/data-quality", strict_slashes=False)
def data_quality():
    try:
        return jsonify(neo4j_service.data_quality_summary())
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.teardown_appcontext
def shutdown_session(exception=None):
    neo4j_service.close()


if __name__ == "__main__":
    app.run(debug=True, port=API_PORT)


