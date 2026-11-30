<?php

declare(strict_types=1);

namespace Tests\Feature;

use App\Models\Category;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Laravel\Sanctum\Sanctum;
use Tests\TestCase;

class ProductWebAndApiConsistencyTest extends TestCase
{
    use RefreshDatabase;

    public function test_web_and_api_create_same_product_state(): void
    {
        $user = User::factory()->create();
        $category = Category::factory()->create();

        // Web channel
        $this->actingAs($user)
            ->post(route('shop.store'), [
                'name' => 'Web Product',
                'sku' => 'WEB-001',
                'price' => 10.5,
                'stock_qty' => 5,
                'category_id' => $category->id,
            ])
            ->assertRedirect(route('shop.index'));

        // API channel
        Sanctum::actingAs($user);
        $this->postJson('/api/v1/products', [
            'name' => 'Api Product',
            'sku' => 'API-001',
            'price' => 20.5,
            'stock_qty' => 7,
            'category_id' => $category->id,
        ])->assertStatus(201);

        $this->assertDatabaseHas('products', ['sku' => 'WEB-001', 'name' => 'Web Product']);
        $this->assertDatabaseHas('products', ['sku' => 'API-001', 'name' => 'Api Product']);
        $this->assertSame(2, \App\Models\Product::count());
    }
}
