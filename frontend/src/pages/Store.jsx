import { useState } from "react";

import CatalogSection from "../components/CatalogSection";
import { seedProducts } from "../services/productService";

function Store() {
	const [status, setStatus] = useState("");

	const handleSeed = async () => {
		try {
			const response = await seedProducts();
			setStatus(response.message);
		} catch {
			setStatus("Seeding failed. Make sure FastAPI and MongoDB are running.");
		}
	};

	return (
		<>
			<CatalogSection
				title="Store"
				subtitle="All core products available across your catalog."
			/>

			<section className="seed-panel">
				<h2>Initialize demo products</h2>
				<p>Use this once to quickly load sample products for all sections.</p>
				<button type="button" onClick={handleSeed}>
					Seed Product Catalog
				</button>
				{status ? <p className="status-text">{status}</p> : null}
			</section>
		</>
	);
}

export default Store;
