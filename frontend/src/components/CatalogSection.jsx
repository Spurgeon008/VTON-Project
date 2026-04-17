import { useEffect, useState } from "react";

import ProductCard from "./ProductCard";
import { getProducts } from "../services/productService";

function CatalogSection({ title, subtitle, category }) {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    const fetchProducts = async () => {
      try {
        setLoading(true);
        const data = await getProducts(category);
        if (active) {
          setProducts(data);
          setError("");
        }
      } catch {
        if (active) {
          setError("Unable to load products. Make sure backend is running.");
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    fetchProducts();

    return () => {
      active = false;
    };
  }, [category]);

  return (
    <section className="page-shell">
      <div className="page-header">
        <h1>{title}</h1>
        <p>{subtitle}</p>
      </div>

      {loading ? <p className="status-text">Loading products...</p> : null}
      {error ? <p className="status-text error">{error}</p> : null}

      {!loading && !error ? (
        <div className="product-grid">
          {products.length > 0 ? (
            products.map((product) => <ProductCard key={product._id} product={product} />)
          ) : (
            <p className="status-text">No products available in this section yet.</p>
          )}
        </div>
      ) : null}
    </section>
  );
}

export default CatalogSection;
