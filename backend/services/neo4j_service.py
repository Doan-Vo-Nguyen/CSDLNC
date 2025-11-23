from neo4j import GraphDatabase
import logging

from config import NEO4J_URI, NEO4J_USER, NEO4J_PASS

logger = logging.getLogger(__name__)


class Neo4jService:
    def __init__(self) -> None:
        self.driver = GraphDatabase.driver(
            NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASS)
        )
        # Verify connectivity early to fail fast
        with self.driver.session() as session:
            session.run("RETURN 1")
        
        # Initialize GDS algorithms
        self._initialize_gds()

    def close(self) -> None:
        try:
            self.driver.close()
        except Exception:
            pass

    def _initialize_gds(self):
        """Initialize GDS algorithms and create projections"""
        try:
            # Use execute_query method as recommended in Neo4j Python docs
            # Create graph projection with actual relationships from your schema
            _, _, _ = self.driver.execute_query("""
                CALL gds.graph.project(
                    'places-graph',
                    ['Place', 'User', 'City', 'Province', 'Package'],
                    {
                        RATED: {orientation: 'UNDIRECTED'},
                        INCLUDES: {orientation: 'UNDIRECTED'},
                        LOCATED_IN: {orientation: 'UNDIRECTED'},
                        BELONGS_TO: {orientation: 'UNDIRECTED'},
                        LIVES_IN: {orientation: 'UNDIRECTED'}
                    }
                )
            """)
            logger.info("GDS graph projection created successfully")
        except Exception as e:
            logger.warning(f"Could not create GDS projection: {e}")

    def get_top_places_gds(self, limit: int = 10):
        """Get top places using GDS PageRank algorithm"""
        try:
            # First check if graph exists, if not create it
            try:
                records, _, _ = self.driver.execute_query("""
                    CALL gds.graph.exists('places-graph')
                    YIELD exists
                    RETURN exists
                """)
                graph_exists = records[0]['exists'] if records else False
                
                if not graph_exists:
                    logger.info("Graph projection not found, creating it...")
                    self._initialize_gds()
            except Exception as e:
                logger.warning(f"Could not check graph existence: {e}")
                self._initialize_gds()
            
            # Use execute_query method as recommended in Neo4j Python docs
            records, _, _ = self.driver.execute_query("""
                CALL gds.pageRank.stream('places-graph')
                YIELD nodeId, score
                WITH nodeId, score, gds.util.asNode(nodeId) AS node
                WITH nodeId, score, 
                     CASE 
                       WHEN node.placeName IS NOT NULL AND node.placeName <> '' THEN node.placeName
                       WHEN node.name IS NOT NULL AND node.name <> '' THEN node.name
                       WHEN node.id IS NOT NULL AND node.id <> '' THEN node.id
                       ELSE 'Địa điểm #' + toString(nodeId)
                     END AS rawName
                RETURN trim(replace(replace(replace(rawName, ']', ''), '[', ''), "'", '')) AS name, 
                       score AS rank
                ORDER BY rank DESC
                LIMIT $limit
            """, limit=limit)
            
            logger.info(f"GDS PageRank returned {len(records)} records")
            return [dict(record) for record in records]
        except Exception as e:
            logger.error(f"GDS PageRank failed: {e}")
            # Fallback to original method
            return self.get_top_places_original(limit)

    def get_top_places_original(self, limit: int = 10):
        """Original method as fallback"""
        try:
            # First try with pagerank property
            records, _, _ = self.driver.execute_query("""
        MATCH (p:Place)
        WHERE p.pagerank IS NOT NULL
                WITH 
                     CASE 
                       WHEN p.placeName IS NOT NULL AND p.placeName <> '' THEN p.placeName
                       WHEN p.name IS NOT NULL AND p.name <> '' THEN p.name
                       WHEN p.id IS NOT NULL AND p.id <> '' THEN p.id
                       ELSE 'Địa điểm #' + toString(id(p))
                     END AS rawName,
                     p.pagerank AS rank
                RETURN trim(replace(replace(replace(rawName, ']', ''), '[', ''), "'", '')) AS name, 
                       rank
                ORDER BY rank DESC
                LIMIT $limit
            """, limit=limit)
            
            if records:
                logger.info(f"Found {len(records)} places with pagerank property")
                return [dict(record) for record in records]
            
            # If no pagerank property, try to get any places with basic ranking
            logger.info("No pagerank property found, using basic place ranking...")
            records, _, _ = self.driver.execute_query("""
                MATCH (p:Place)
                OPTIONAL MATCH (u:User)-[r:RATED]->(p)
                WITH p, count(r) as rating_count, avg(r.score) as avg_rating,
                     CASE 
                       WHEN p.placeName IS NOT NULL AND p.placeName <> '' THEN p.placeName
                       WHEN p.name IS NOT NULL AND p.name <> '' THEN p.name
                       WHEN p.id IS NOT NULL AND p.id <> '' THEN p.id
                       ELSE 'Địa điểm #' + toString(id(p))
                     END AS rawName
                RETURN trim(replace(replace(replace(rawName, ']', ''), '[', ''), "'", '')) AS name, 
                       coalesce(avg_rating, 0) * (1 + rating_count * 0.1) AS rank
        ORDER BY rank DESC
        LIMIT $limit
            """, limit=limit)
            
            logger.info(f"Fallback returned {len(records)} places")
            return [dict(record) for record in records]
        except Exception as e:
            logger.error(f"Original PageRank fallback failed: {e}")
            return []

    def get_community_detection(self, algorithm: str = "louvain", limit: int = 20):
        """Get community detection results using GDS"""
        try:
            if algorithm == "louvain":
                records, _, _ = self.driver.execute_query("""
                    CALL gds.louvain.stream('places-graph')
                    YIELD nodeId, communityId
                    RETURN gds.util.asNode(nodeId).placeName AS name, communityId
                    ORDER BY communityId, name
                    LIMIT $limit
                """, limit=limit)
            elif algorithm == "label_propagation":
                records, _, _ = self.driver.execute_query("""
                    CALL gds.labelPropagation.stream('places-graph')
                    YIELD nodeId, communityId
                    RETURN gds.util.asNode(nodeId).placeName AS name, communityId
                    ORDER BY communityId, name
                    LIMIT $limit
                """, limit=limit)
            else:
                raise ValueError(f"Unsupported algorithm: {algorithm}")
            
            return [dict(record) for record in records]
        except Exception as e:
            logger.error(f"Community detection failed: {e}")
            return []

    def search_places_flexible(self, query: str, search_type: str = "all", limit: int = 20):
        """Flexible search for places based on city, province, place name, or package"""
        try:
            if search_type == "city":
                records, _, _ = self.driver.execute_query("""
                    MATCH (p:Place)-[:LOCATED_IN]->(c:City)
                    WHERE toLower(c.cityName) CONTAINS toLower($query)
                    RETURN p.placeName AS name, null AS lat, null AS lng,
                           c.cityName AS city, null AS description
                    ORDER BY p.placeName
                    LIMIT $limit
                """, query=query, limit=limit)
            elif search_type == "province":
                records, _, _ = self.driver.execute_query("""
                    MATCH (p:Place)-[:LOCATED_IN]->(c:City)-[:BELONGS_TO]->(pr:Province)
                    WHERE toLower(pr.provinceName) CONTAINS toLower($query)
                    RETURN p.placeName AS name, null AS lat, null AS lng,
                           c.cityName AS city, pr.provinceName AS province, null AS description
                    ORDER BY p.placeName
                    LIMIT $limit
                """, query=query, limit=limit)
            elif search_type == "place":
                records, _, _ = self.driver.execute_query("""
                    MATCH (p:Place)
                    WHERE toLower(p.placeName) CONTAINS toLower($query)
                    RETURN p.placeName AS name, null AS lat, null AS lng,
                           null AS description
                    ORDER BY p.placeName
                    LIMIT $limit
                """, query=query, limit=limit)
            elif search_type == "package":
                records, _, _ = self.driver.execute_query("""
                    MATCH (pkg:Package)-[:INCLUDES]->(p:Place)
                    WHERE toLower(pkg.packageName) CONTAINS toLower($query)
                    RETURN p.placeName AS name, null AS lat, null AS lng,
                           pkg.packageName AS package, null AS description
                    ORDER BY p.placeName
                    LIMIT $limit
                """, query=query, limit=limit)
            else:  # search_type == "all"
                # First try to find exact city match
                city_records, _, _ = self.driver.execute_query("""
                    MATCH (p:Place)-[:LOCATED_IN]->(c:City)
                    WHERE toLower(c.cityName) = toLower($query)
                    RETURN p.placeName AS name, null AS lat, null AS lng,
                           c.cityName AS city, null AS province,
                           null AS packages, null AS description
                    ORDER BY p.placeName
                    LIMIT $limit
                """, query=query, limit=limit)
                
                if city_records:
                    return [dict(record) for record in city_records]
                
                # If no exact city match, try province match
                province_records, _, _ = self.driver.execute_query("""
                    MATCH (p:Place)-[:LOCATED_IN]->(c:City)-[:BELONGS_TO]->(pr:Province)
                    WHERE toLower(pr.provinceName) = toLower($query)
                    RETURN p.placeName AS name, null AS lat, null AS lng,
                           c.cityName AS city, pr.provinceName AS province,
                           null AS packages, null AS description
                    ORDER BY p.placeName
                    LIMIT $limit
                """, query=query, limit=limit)
                
                if province_records:
                    return [dict(record) for record in province_records]
                
                # If no exact matches, do general search with ranking
                records, _, _ = self.driver.execute_query("""
                    MATCH (p:Place)
                    OPTIONAL MATCH (p)-[:LOCATED_IN]->(c:City)
                    OPTIONAL MATCH (c)-[:BELONGS_TO]->(pr:Province)
                    OPTIONAL MATCH (pkg:Package)-[:INCLUDES]->(p)
                    WHERE toLower(p.placeName) CONTAINS toLower($query)
                       OR toLower(c.cityName) CONTAINS toLower($query)
                       OR toLower(pr.provinceName) CONTAINS toLower($query)
                       OR toLower(pkg.packageName) CONTAINS toLower($query)
                    WITH p, c, pr, collect(DISTINCT pkg.packageName) AS packages,
                         CASE 
                           WHEN toLower(c.cityName) = toLower($query) THEN 3
                           WHEN toLower(pr.provinceName) = toLower($query) THEN 2
                           WHEN toLower(c.cityName) CONTAINS toLower($query) THEN 1
                           WHEN toLower(pr.provinceName) CONTAINS toLower($query) THEN 1
                           ELSE 0
                         END AS relevance_score
                    RETURN p.placeName AS name, null AS lat, null AS lng,
                           c.cityName AS city, pr.provinceName AS province,
                           packages, null AS description, relevance_score
                    ORDER BY relevance_score DESC, p.placeName
                    LIMIT $limit
                """, query=query, limit=limit)
            
            return [dict(record) for record in records]
        except Exception as e:
            logger.error(f"Flexible search failed: {e}")
            return []

    def search_places_ranked(self, query: str, limit: int = 30):
        """Ranked search with improved relevance scoring prioritizing exact city/province matches.
        Score weights:
          - Exact city match: +5
          - Exact province match: +4
          - Exact place/package match: +3
          - Starts with: +2
          - Contains: +1
        Ties are broken by rating_count (popularity) then name asc.
        """
        try:
            q = query or ""
            records, _, _ = self.driver.execute_query(
                """
                WITH toLower($q) AS q
                MATCH (p:Place)
                OPTIONAL MATCH (p)-[:LOCATED_IN]->(c:City)
                OPTIONAL MATCH (c)-[:BELONGS_TO]->(pr:Province)
                OPTIONAL MATCH (pkg:Package)-[:INCLUDES]->(p)
                OPTIONAL MATCH (u:User)-[r:RATED]->(p)
                WITH p, c, pr, collect(DISTINCT pkg.packageName) AS pkgs,
                     count(r) AS rating_count,
                     toLower(p.placeName) AS pn,
                     toLower(c.cityName) AS cn,
                     toLower(pr.provinceName) AS prn,
                     [pkg IN pkgs | toLower(pkg)] AS pkns,
                     q
                WITH p, c, pr, pkgs, rating_count, q,
                     CASE 
                       WHEN cn = q THEN 5
                       WHEN prn = q THEN 4
                       WHEN pn = q OR any(x IN pkns WHERE x = q) THEN 3
                       WHEN pn STARTS WITH q OR cn STARTS WITH q OR prn STARTS WITH q 
                            OR any(x IN pkns WHERE x STARTS WITH q) THEN 2
                       WHEN pn CONTAINS q OR cn CONTAINS q OR prn CONTAINS q 
                            OR any(x IN pkns WHERE x CONTAINS q) THEN 1
                       ELSE 0
                     END AS score
                WHERE score > 0
                RETURN DISTINCT trim(replace(replace(replace(p.placeName, ']', ''), '[', ''), "'", '')) AS name,
                       null AS lat,
                       null AS lng,
                       c.cityName AS city,
                       pr.provinceName AS province,
                       pkgs AS packages,
                       null AS description,
                       score,
                       rating_count
                ORDER BY score DESC, rating_count DESC, name ASC
                LIMIT $limit
                """,
                q=q,
                limit=limit,
            )
            return [dict(record) for record in records]
        except Exception as e:
            logger.error(f"Ranked search failed: {e}")
            return []

    def list_cities(self, q: str = "", limit: int = 100):
        """List cities optionally filtered by query, with counts of places."""
        try:
            records, _, _ = self.driver.execute_query(
                """
                WITH toLower($q) AS q
                MATCH (c:City)
                OPTIONAL MATCH (p:Place)-[:LOCATED_IN]->(c)
                WITH c, count(p) AS place_count
                WHERE q = '' OR toLower(c.cityName) CONTAINS q
                RETURN c.cityName AS city, place_count
                ORDER BY place_count DESC, city ASC
                LIMIT $limit
                """,
                q=q,
                limit=limit,
            )
            return [dict(record) for record in records]
        except Exception as e:
            logger.error(f"List cities failed: {e}")
            return []

    def list_provinces(self, q: str = "", limit: int = 100):
        """List provinces optionally filtered by query, with counts of cities and places."""
        try:
            records, _, _ = self.driver.execute_query(
                """
                WITH toLower($q) AS q
                MATCH (pr:Province)
                OPTIONAL MATCH (c:City)-[:BELONGS_TO]->(pr)
                OPTIONAL MATCH (p:Place)-[:LOCATED_IN]->(c)
                WITH pr, count(DISTINCT c) AS city_count, count(DISTINCT p) AS place_count
                WHERE q = '' OR toLower(pr.provinceName) CONTAINS q
                RETURN pr.provinceName AS province, city_count, place_count
                ORDER BY place_count DESC, province ASC
                LIMIT $limit
                """,
                q=q,
                limit=limit,
            )
            return [dict(record) for record in records]
        except Exception as e:
            logger.error(f"List provinces failed: {e}")
            return []

    def data_quality_summary(self):
        """Basic data quality summary to find missing relationships and orphan nodes."""
        try:
            records, _, _ = self.driver.execute_query(
                """
                CALL {
                  MATCH (p:Place)
                  RETURN count(p) AS total_places
                }
                CALL {
                  MATCH (p:Place)
                  WHERE NOT (p)-[:LOCATED_IN]->(:City)
                  RETURN count(p) AS places_without_city
                }
                CALL {
                  MATCH (c:City)
                  RETURN count(c) AS total_cities
                }
                CALL {
                  MATCH (c:City)
                  WHERE NOT (c)-[:BELONGS_TO]->(:Province)
                  RETURN count(c) AS cities_without_province
                }
                CALL {
                  MATCH (pr:Province)
                  RETURN count(pr) AS total_provinces
                }
                CALL {
                  MATCH (pkg:Package)
                  WHERE NOT (pkg)-[:INCLUDES]->(:Place)
                  RETURN count(pkg) AS packages_without_places
                }
                RETURN total_places, places_without_city,
                       total_cities, cities_without_province,
                       total_provinces, packages_without_places
                """
            )
            return dict(records[0]) if records else {}
        except Exception as e:
            logger.error(f"Data quality summary failed: {e}")
            return {}

    def get_top_places(self, limit: int = 10):
        """Wrapper method - uses GDS by default"""
        return self.get_top_places_gds(limit)

    def get_popular_recommendations(self, limit: int = 10):
        """Get popular recommendations based on high ratings and popularity"""
        try:
            records, _, _ = self.driver.execute_query("""
                MATCH (p:Place)
                OPTIONAL MATCH (u:User)-[r:RATED]->(p)
                WITH p, 
                     count(r) as rating_count,
                     avg(r.score) as avg_rating,
                     collect(r.score) as all_ratings
                WHERE rating_count >= 2 AND avg_rating >= 4.0
                RETURN p.placeName AS name, 
                       avg_rating AS score,
                       rating_count AS review_count,
                       null AS lat,
                       null AS lng,
                       null AS description
                ORDER BY avg_rating DESC, rating_count DESC
                LIMIT $limit
            """, limit=limit)
            return [dict(record) for record in records]
        except Exception as e:
            logger.error(f"Popular recommendations failed: {e}")
            return []

    def recommend_for_user(
        self, user_id: str, limit_similar: int = 5, limit_rec: int = 5
    ):
        try:
            records, _, _ = self.driver.execute_query("""
        MATCH (u1:User {userId: $userId})-[r1:RATED]->(p:Place)<-[r2:RATED]-(u2:User)
        WHERE abs(r1.score - r2.score) < 1
        WITH u1, u2, count(*) AS similarScore
        ORDER BY similarScore DESC
        LIMIT $limitSimilar
        MATCH (u2)-[r3:RATED]->(rec:Place)
        WHERE NOT ( (u1)-[:RATED]->(rec) )
        RETURN rec.placeName AS name, avg(r3.score) AS score
        ORDER BY score DESC
        LIMIT $limitRec
            """, userId=user_id, limitSimilar=limit_similar, limitRec=limit_rec)
            return [dict(record) for record in records]
        except Exception as e:
            logger.error(f"Recommendation failed: {e}")
            return []

    def get_popular_searches(self, limit_per_category: int = 4):
        """Get popular searches categorized by provinces, cities, and packages"""
        try:
            # Get popular provinces
            province_records, _, _ = self.driver.execute_query("""
                MATCH (pr:Province)
                OPTIONAL MATCH (c:City)-[:BELONGS_TO]->(pr)
                OPTIONAL MATCH (p:Place)-[:LOCATED_IN]->(c)
                WITH pr, count(DISTINCT p) AS place_count
                WHERE place_count > 0
                RETURN pr.provinceName AS name, 'tỉnh' AS type, place_count
                ORDER BY place_count DESC
                LIMIT $limit
            """, limit=limit_per_category)
            
            # Get popular cities
            city_records, _, _ = self.driver.execute_query("""
                MATCH (c:City)
                OPTIONAL MATCH (p:Place)-[:LOCATED_IN]->(c)
                WITH c, count(p) AS place_count
                WHERE place_count > 0
                RETURN c.cityName AS name, 'thành phố' AS type, place_count
                ORDER BY place_count DESC
                LIMIT $limit
            """, limit=limit_per_category)
            
            # Get popular packages
            package_records, _, _ = self.driver.execute_query("""
                MATCH (pkg:Package)
                OPTIONAL MATCH (pkg)-[:INCLUDES]->(p:Place)
                WITH pkg, count(p) AS place_count
                WHERE place_count > 0
                RETURN pkg.packageName AS name, 'gói' AS type, place_count
                ORDER BY place_count DESC
                LIMIT $limit
            """, limit=limit_per_category)
            
            return {
                'provinces': [dict(record) for record in province_records],
                'cities': [dict(record) for record in city_records],
                'packages': [dict(record) for record in package_records]
            }
        except Exception as e:
            logger.error(f"Get popular searches failed: {e}")
            return {
                'provinces': [],
                'cities': [],
                'packages': []
            }

    def get_city_coordinates(self, city_name: str):
        """Get coordinates for a city using default coordinates for major Indonesian cities"""
        try:
            # Default coordinates for major Indonesian cities
            default_coordinates = {
                'jakarta': {'lat': -6.2088, 'lng': 106.8456, 'name': 'Jakarta'},
                'bandung': {'lat': -6.9175, 'lng': 107.6191, 'name': 'Bandung'},
                'surabaya': {'lat': -7.2575, 'lng': 112.7521, 'name': 'Surabaya'},
                'yogyakarta': {'lat': -7.7956, 'lng': 110.3695, 'name': 'Yogyakarta'},
                'medan': {'lat': 3.5952, 'lng': 98.6722, 'name': 'Medan'},
                'makassar': {'lat': -5.1477, 'lng': 119.4327, 'name': 'Makassar'},
                'semarang': {'lat': -6.9667, 'lng': 110.4167, 'name': 'Semarang'},
                'palembang': {'lat': -2.9888, 'lng': 104.7644, 'name': 'Palembang'},
                'denpasar': {'lat': -8.6500, 'lng': 115.2167, 'name': 'Denpasar'},
                'bali': {'lat': -8.3405, 'lng': 115.0920, 'name': 'Bali'},
                'jawa barat': {'lat': -6.9175, 'lng': 107.6191, 'name': 'Jawa Barat'},
                'jawa tengah': {'lat': -7.7956, 'lng': 110.3695, 'name': 'Jawa Tengah'},
                'jawa timur': {'lat': -7.2575, 'lng': 112.7521, 'name': 'Jawa Timur'},
                'sumatera utara': {'lat': 3.5952, 'lng': 98.6722, 'name': 'Sumatera Utara'},
                'sumatera selatan': {'lat': -2.9888, 'lng': 104.7644, 'name': 'Sumatera Selatan'},
                'sulawesi selatan': {'lat': -5.1477, 'lng': 119.4327, 'name': 'Sulawesi Selatan'},
                'banten': {'lat': -6.2088, 'lng': 106.8456, 'name': 'Banten'},
                'dki jakarta': {'lat': -6.2088, 'lng': 106.8456, 'name': 'DKI Jakarta'}
            }
            
            city_lower = city_name.lower().strip()
            
            # Try exact match first
            if city_lower in default_coordinates:
                return default_coordinates[city_lower]
            
            # Try partial match
            for key, coords in default_coordinates.items():
                if key in city_lower or city_lower in key:
                    return coords
            
            # Try to match individual words
            for key, coords in default_coordinates.items():
                key_words = key.split()
                city_words = city_lower.split()
                if any(word in city_words for word in key_words):
                    return coords
            
            # Default to Jakarta if no match found
            return default_coordinates['jakarta']
            
        except Exception as e:
            logger.error(f"Get city coordinates failed: {e}")
            # Return Jakarta as fallback
            return {'lat': -6.2088, 'lng': 106.8456, 'name': 'Jakarta'}


