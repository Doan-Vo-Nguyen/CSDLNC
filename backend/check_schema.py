#!/usr/bin/env python3
"""
Script to check Neo4j database schema and available properties
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.neo4j_service import Neo4jService
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_place_properties():
    """Check what properties are available on Place nodes"""
    try:
        service = Neo4jService()
        
        # Check Place node properties
        logger.info("Checking Place node properties...")
        records, _, _ = service.driver.execute_query("""
            MATCH (p:Place)
            RETURN keys(p) as properties
            LIMIT 5
        """)
        
        if records:
            logger.info("Available properties on Place nodes:")
            for record in records:
                logger.info(f"  - {record['properties']}")
        
        # Check if we have any Place nodes
        records, _, _ = service.driver.execute_query("""
            MATCH (p:Place)
            RETURN count(p) as place_count
        """)
        
        if records:
            count = records[0]['place_count']
            logger.info(f"Total Place nodes: {count}")
        
        # Check sample Place node
        records, _, _ = service.driver.execute_query("""
            MATCH (p:Place)
            RETURN p
            LIMIT 1
        """)
        
        if records:
            logger.info("Sample Place node:")
            place = records[0]['p']
            logger.info(f"  - {dict(place)}")
        
        service.close()
        return True
        
    except Exception as e:
        logger.error(f"Schema check failed: {e}")
        return False

if __name__ == "__main__":
    success = check_place_properties()
    if success:
        print("\n🎉 Schema check completed!")
        sys.exit(0)
    else:
        print("\n💥 Schema check failed!")
        sys.exit(1)
