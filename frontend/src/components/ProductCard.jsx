import { Link } from "react-router-dom";

function ProductCard({ product }) {
  return (
    <Link to={`/products/${product._id}`} className="product-card-link">
      <article className="product-card">
      <div className="image-wrap">
        <img src={product.image_url} alt={product.name} loading="lazy" />
      </div>
      <div className="product-body">
        <h3>{product.name}</h3>
        <p>{product.description}</p>
        <div className="product-meta">
          <span>${product.price.toFixed(2)}</span>
          <span>Stock: {product.stock}</span>
          <span>{product.rating.toFixed(1)} / 5</span>
        </div>
      </div>
      </article>
    </Link>
  );
}

export default ProductCard;
