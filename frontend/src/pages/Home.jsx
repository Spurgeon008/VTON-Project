import { Link } from "react-router-dom";

function Home() {
	return (
		<section className="home-hero">
			<p className="eyebrow">Personalized Fashion Commerce</p>
			<h1>Build your style from weather, wardrobe, and AI suggestions.</h1>
			<p>
				FashionAI combines classic store browsing, quick checkout picks, and intelligent
				recommendations to help you shop smarter.
			</p>
			<div className="hero-actions">
				<Link to="/store" className="hero-btn primary">
					Explore Store
				</Link>
				<Link to="/ai-style" className="hero-btn secondary">
					Open AI Style
				</Link>
			</div>
		</section>
	);
}

export default Home;
