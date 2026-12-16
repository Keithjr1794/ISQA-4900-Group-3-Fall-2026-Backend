self.restaurant.refresh_from_db()
        self.assertEqual(self.restaurant.name, "Updated Restaurant")

    def test_other_user_cannot_update(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.patch(
            f"/api/restaurants/{self.restaurant.id}/",
            {"name": "Unauthorized Change"}
        )

        self.assertEqual(response.status_code, 403)
        self.restaurant.refresh_from_db()
        self.assertEqual(self.restaurant.name, "Bella Italia")

    def test_owner_can_delete(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.delete(
            f"/api/restaurants/{self.restaurant.id}/"
        )

        self.assertEqual(response.status_code, 204)
        self.assertFalse(
            Restaurant.objects.filter(id=self.restaurant.id).exists()
        )

    def test_other_user_cannot_delete(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.delete(
            f"/api/restaurants/{self.restaurant.id}/"
        )

        self.assertEqual(response.status_code, 403)
        self.assertTrue(
            Restaurant.objects.filter(id=self.restaurant.id).exists()
        )

    def test_anonymous_cannot_create(self):
        response = self.client.post("/api/restaurants/", {
            "name": "Unauthorized Restaurant",
            "address": "123 Main Street",
            "city": "Omaha",
            "state": "NE",
            "category": self.category.id
        })

        self.assertIn(response.status_code, [401, 403])

    def test_invalid_rating(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post("/api/reviews/", {
            "restaurant": self.restaurant.id,
            "rating": 6,
            "comment": "Invalid rating"
        })

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Review.objects.count(), 0)

    def test_review_owner_can_edit_but_other_user_cannot(self):
        review = Review.objects.create(
            user=self.owner,
            restaurant=self.restaurant,
            rating=3,
            comment="Original experience",
        )
        url = f"/api/reviews/{review.id}/"

        self.client.force_authenticate(user=self.owner)
        response = self.client.patch(url, {"rating": 5, "comment": "Much better"})
        self.assertEqual(response.status_code, 200)

        self.client.force_authenticate(user=self.other_user)
        response = self.client.patch(url, {
            "rating": 1,
            "comment": "Changed by another user",
            "user": self.other_user.id,
        })
        self.assertEqual(response.status_code, 403)
        review.refresh_from_db()
        self.assertEqual((review.rating, review.comment, review.user_id),
                         (5, "Much better", self.owner.id))

        self.client.force_authenticate(user=None)
        response = self.client.patch(url, {"rating": 1})
        self.assertIn(response.status_code, (401, 403))
