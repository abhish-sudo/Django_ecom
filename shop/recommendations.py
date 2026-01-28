"""Efficient recommendation engine using collaborative and content-based filtering."""
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from collections import defaultdict
from django.db.models import Count, Q
from .models import Interaction, Product


class RecommendationEngine:
    """Simple and efficient recommendation system."""
    
    def __init__(self):
        self.interaction_weights = {
            'view': 1,
            'cart': 3,
            'purchase': 10
        }
    
    def get_user_interactions(self, user_id):
        """Get user's interaction history."""
        interactions = Interaction.objects.filter(user_id=user_id)
        return {
            i.product_id: self.interaction_weights[i.interaction_type]
            for i in interactions
        }
    
    def collaborative_filtering(self, user_id, n=10):
        """Recommend products based on similar users."""
        # Build user-item matrix
        interactions = Interaction.objects.all().values('user_id', 'product_id', 'interaction_type')
        
        user_products = defaultdict(lambda: defaultdict(int))
        for i in interactions:
            user_products[i['user_id']][i['product_id']] += self.interaction_weights[i['interaction_type']]
        
        if user_id not in user_products:
            return []
        
        # Convert to matrix
        all_users = list(user_products.keys())
        all_products = set()
        for products in user_products.values():
            all_products.update(products.keys())
        all_products = list(all_products)
        
        # Create user-item matrix
        matrix = np.zeros((len(all_users), len(all_products)))
        user_idx = {uid: idx for idx, uid in enumerate(all_users)}
        product_idx = {pid: idx for idx, pid in enumerate(all_products)}
        
        for uid, products in user_products.items():
            for pid, score in products.items():
                matrix[user_idx[uid]][product_idx[pid]] = score
        
        # Find similar users
        if user_id not in user_idx:
            return []
        
        current_user_idx = user_idx[user_id]
        similarities = cosine_similarity([matrix[current_user_idx]], matrix)[0]
        
        # Get recommendations from similar users
        similar_users = np.argsort(similarities)[::-1][1:6]  # Top 5 similar users
        recommendations = defaultdict(float)
        
        current_user_products = set(user_products[user_id].keys())
        
        for sim_user_idx in similar_users:
            sim_user_id = all_users[sim_user_idx]
            sim_score = similarities[sim_user_idx]
            
            for product_id, score in user_products[sim_user_id].items():
                if product_id not in current_user_products:
                    recommendations[product_id] += score * sim_score
        
        # Sort and return top N
        top_products = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)[:n]
        return [pid for pid, _ in top_products]
    
    def content_based_filtering(self, user_id, n=10):
        """Recommend similar products based on user's history."""
        # Get user's liked products
        user_interactions = self.get_user_interactions(user_id)
        
        if not user_interactions:
            return self.get_popular_products(n)
        
        # Get user's product IDs
        user_product_ids = list(user_interactions.keys())
        
        # Get all products
        products = Product.objects.all().values('id', 'name', 'description', 'category__name')
        
        # Create product features
        product_texts = {}
        product_ids = []
        
        for p in products:
            product_ids.append(p['id'])
            product_texts[p['id']] = f"{p['name']} {p['description']} {p['category__name']}"
        
        # TF-IDF vectorization
        vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
        tfidf_matrix = vectorizer.fit_transform([product_texts[pid] for pid in product_ids])
        
        # Calculate similarities
        similarities = cosine_similarity(tfidf_matrix)
        
        # Find similar products
        recommendations = defaultdict(float)
        product_idx = {pid: idx for idx, pid in enumerate(product_ids)}
        
        for user_product_id, weight in user_interactions.items():
            if user_product_id not in product_idx:
                continue
            
            idx = product_idx[user_product_id]
            similar_scores = similarities[idx]
            
            for i, score in enumerate(similar_scores):
                pid = product_ids[i]
                if pid not in user_interactions:
                    recommendations[pid] += score * weight
        
        # Sort and return top N
        top_products = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)[:n]
        return [pid for pid, _ in top_products]
    
    def hybrid_recommendations(self, user_id, n=10):
        """Combine collaborative and content-based filtering."""
        cf_recs = self.collaborative_filtering(user_id, n=n*2)
        cb_recs = self.content_based_filtering(user_id, n=n*2)
        
        # Combine and deduplicate
        combined = []
        seen = set()
        
        # Interleave recommendations
        max_len = max(len(cf_recs), len(cb_recs))
        for i in range(max_len):
            if i < len(cf_recs) and cf_recs[i] not in seen:
                combined.append(cf_recs[i])
                seen.add(cf_recs[i])
            if i < len(cb_recs) and cb_recs[i] not in seen:
                combined.append(cb_recs[i])
                seen.add(cb_recs[i])
            
            if len(combined) >= n:
                break
        
        return combined[:n]
    
    def get_popular_products(self, n=10):
        """Get most popular products (fallback)."""
        return list(
            Product.objects.annotate(
                interaction_count=Count('interaction')
            ).order_by('-interaction_count', '-view_count')[:n]
            .values_list('id', flat=True)
        )
    
    def get_recommendations(self, user_id, n=10):
        """Main method to get recommendations."""
        # Try hybrid approach first
        recommendations = self.hybrid_recommendations(user_id, n)
        
        # If not enough, add popular products
        if len(recommendations) < n:
            popular = self.get_popular_products(n - len(recommendations))
            recommendations.extend([p for p in popular if p not in recommendations])
        
        return Product.objects.filter(id__in=recommendations[:n])
