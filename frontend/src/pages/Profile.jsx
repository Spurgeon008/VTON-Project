import { useEffect, useMemo, useState } from "react";

import { getProfile, upsertProfile } from "../services/profileService";

const PROFILE_STORAGE_KEY = "fashionai_profile_v1";

const emptyProfile = {
	name: "",
	gender: "",
	age: "",
	weight: "",
	location: "",
	headShot: "",
	halfBodyShot: "",
	fullBodyShot: "",
};

function Profile() {
	const [profile, setProfile] = useState(emptyProfile);
	const [status, setStatus] = useState("");

	useEffect(() => {
		let active = true;

		const loadProfile = async () => {
			try {
				const data = await getProfile();
				if (active) {
					setProfile({
						...emptyProfile,
						name: data.name || "",
						gender: data.gender || "",
						age: data.age ? String(data.age) : "",
						weight: data.weight ? String(data.weight) : "",
						location: data.location || "",
						headShot: data.head_shot || "",
						halfBodyShot: data.half_body_shot || "",
						fullBodyShot: data.full_body_shot || "",
					});
				}
			} catch {
				try {
					const savedProfile = localStorage.getItem(PROFILE_STORAGE_KEY);
					if (savedProfile && active) {
						setProfile({ ...emptyProfile, ...JSON.parse(savedProfile) });
					}
				} catch {
					if (active) {
						setStatus("Could not load saved profile.");
					}
				}
			}
		};

		loadProfile();

		return () => {
			active = false;
		};
	}, []);

	const canSave = useMemo(() => {
		return profile.name && profile.gender && profile.age && profile.weight && profile.location;
	}, [profile]);

	const handleInputChange = (event) => {
		const { name, value } = event.target;
		setProfile((current) => ({ ...current, [name]: value }));
	};

	const handleImageChange = (field) => (event) => {
		const file = event.target.files?.[0];
		if (!file) {
			return;
		}

		const reader = new FileReader();
		reader.onload = () => {
			setProfile((current) => ({ ...current, [field]: String(reader.result || "") }));
		};
		reader.readAsDataURL(file);
	};

	const handleSave = async () => {
		try {
			const payload = {
				user_id: "default-user",
				name: profile.name,
				gender: profile.gender,
				age: Number(profile.age),
				weight: Number(profile.weight),
				location: profile.location,
				head_shot: profile.headShot,
				half_body_shot: profile.halfBodyShot,
				full_body_shot: profile.fullBodyShot,
			};

			await upsertProfile(payload);
			localStorage.setItem(PROFILE_STORAGE_KEY, JSON.stringify(profile));
			setStatus("Profile saved to backend for virtual try-on.");
		} catch {
			setStatus("Could not save profile to backend.");
		}
	};

	return (
		<section className="profile-shell">
			<h1>Profile</h1>
			<p>Add your details and photo set for virtual try-on.</p>

			<div className="profile-form-grid">
				<label>
					Name
					<input name="name" value={profile.name} onChange={handleInputChange} placeholder="John Doe" />
				</label>

				<label>
					Gender
					<select name="gender" value={profile.gender} onChange={handleInputChange}>
						<option value="">Select gender</option>
						<option value="male">Male</option>
						<option value="female">Female</option>
						<option value="non-binary">Non-binary</option>
						<option value="prefer-not-to-say">Prefer not to say</option>
					</select>
				</label>

				<label>
					Age
					<input
						name="age"
						type="number"
						min="1"
						max="120"
						value={profile.age}
						onChange={handleInputChange}
						placeholder="26"
					/>
				</label>

				<label>
					Weight (kg)
					<input
						name="weight"
						type="number"
						min="1"
						max="300"
						value={profile.weight}
						onChange={handleInputChange}
						placeholder="72"
					/>
				</label>

				<label>
					Location
					<input
						name="location"
						value={profile.location}
						onChange={handleInputChange}
						placeholder="Bengaluru, India"
					/>
				</label>
			</div>

			<div className="photo-grid">
				<div className="photo-slot">
					<h2>Head Shot</h2>
					<input type="file" accept="image/*" onChange={handleImageChange("headShot")} />
					{profile.headShot ? <img src={profile.headShot} alt="Head shot preview" /> : <p>No image selected.</p>}
				</div>

				<div className="photo-slot">
					<h2>Half Body Shot</h2>
					<input type="file" accept="image/*" onChange={handleImageChange("halfBodyShot")} />
					{profile.halfBodyShot ? (
						<img src={profile.halfBodyShot} alt="Half body shot preview" />
					) : (
						<p>No image selected.</p>
					)}
				</div>

				<div className="photo-slot">
					<h2>Full Body Shot</h2>
					<input type="file" accept="image/*" onChange={handleImageChange("fullBodyShot")} />
					{profile.fullBodyShot ? <img src={profile.fullBodyShot} alt="Full body shot preview" /> : <p>No image selected.</p>}
				</div>
			</div>

			<button type="button" onClick={handleSave} className="save-profile-btn" disabled={!canSave}>
				Save Profile
			</button>
			{status ? <p className="status-text">{status}</p> : null}
		</section>
	);
}

export default Profile;
