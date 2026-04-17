import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { getProductById } from "../services/productService";

function ProductDetail() {
  const { productId } = useParams();
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [vtonImageFile, setVtonImageFile] = useState("");
  const [vtonVideoFile, setVtonVideoFile] = useState("");

  useEffect(() => {
    let active = true;

    const fetchProduct = async () => {
      try {
        setLoading(true);
        const data = await getProductById(productId);
        if (active) {
          setProduct(data);
          setError("");
        }
      } catch {
        if (active) {
          setError("Unable to load this product.");
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    fetchProduct();

    return () => {
      active = false;
    };
  }, [productId]);

  if (loading) {
    return <p className="status-text">Loading product...</p>;
  }

  if (error || !product) {
    return (
      <section className="product-detail-shell">
        <p className="status-text error">{error || "Product not found."}</p>
        <Link to="/store" className="hero-btn secondary">
          Back to Store
        </Link>
      </section>
    );
  }

  return (
    <section className="product-detail-shell">
      <Link to="/store" className="back-link">
        Back to Store
      </Link>

      <div className="product-detail-grid">
        <div className="product-detail-image">
          <img src={product.image_url} alt={product.name} />
        </div>

        <article className="product-detail-card">
          <p className="product-category">{product.category.replace("-", " ")}</p>
          <h1>{product.name}</h1>
          <p>{product.description}</p>

          <div className="product-meta detail">
            <span>${product.price.toFixed(2)}</span>
            <span>Stock: {product.stock}</span>
            <span>{product.rating.toFixed(1)} / 5</span>
          </div>

          <button type="button" className="hero-btn primary">
            Add to Cart
          </button>
        </article>
      </div>

      <section className="vton-sections">
        <article className="vton-card">
          <h2>VTON Image</h2>
          <p>Upload a person image to preview this product as a virtual try-on image.</p>
          <label className="vton-input-wrap">
            <span>Person photo</span>
            <input
              type="file"
              accept="image/*"
              onChange={(event) => setVtonImageFile(event.target.files?.[0]?.name || "")}
            />
          </label>
          {vtonImageFile ? <p className="status-text">Selected: {vtonImageFile}</p> : null}
          <button type="button" className="hero-btn secondary">
            Generate VTON Image
          </button>
        </article>

        <article className="vton-card">
          <h2>VTON Video</h2>
          <p>Upload a short person video clip to generate a motion try-on preview.</p>
          <label className="vton-input-wrap">
            <span>Person video</span>
            <input
              type="file"
              accept="video/*"
              onChange={(event) => setVtonVideoFile(event.target.files?.[0]?.name || "")}
            />
          </label>
          {vtonVideoFile ? <p className="status-text">Selected: {vtonVideoFile}</p> : null}
          <button type="button" className="hero-btn secondary">
            Generate VTON Video
          </button>
        </article>
      </section>
    </section>
  );
}

export default ProductDetail;
