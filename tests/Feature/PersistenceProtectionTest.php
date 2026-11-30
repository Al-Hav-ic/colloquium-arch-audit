<?php

declare(strict_types=1);

namespace Tests\Feature;

use App\Models\Category;
use App\Models\Product;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class PersistenceProtectionTest extends TestCase
{
    use RefreshDatabase;

    /**
     * $fillable відсікає службові поля (id, created_at), а $casts
     * нормалізує типи під час запису/читання моделі.
     */
    public function test_fillable_ignores_service_fields_and_casts_normalize_types(): void
    {
        $category = Category::factory()->create();

        $product = Product::create([
            'id' => 999999,
            'category_id' => $category->id,
            'sku' => 'MASS-001',
            'name' => 'Mass Assignment Test',
            'price' => '199.90',
            'stock_qty' => '7',
            'is_active' => '1',
            'created_at' => '2000-01-01 00:00:00',
        ]);

        $this->assertNotSame(999999, $product->id);
        $this->assertSame(199.90, $product->price);
        $this->assertIsInt($product->stock_qty);
        $this->assertTrue($product->is_active);
        $this->assertNotSame('2000-01-01 00:00:00', $product->created_at->format('Y-m-d H:i:s'));
    }

    /**
     * Навіть якщо клієнт передасть user_id у формі, FormRequest + DTO
     * не пропускають його, а сервіс призначає власника з сесії.
     */
    public function test_request_cannot_spoof_product_owner(): void
    {
        $owner = User::factory()->create();
        $attacker = User::factory()->create();
        $category = Category::factory()->create();

        $this->actingAs($attacker)
            ->post(route('shop.store'), [
                'name' => 'Спроба підміни власника',
                'sku' => 'SPOOF-001',
                'price' => 10,
                'stock_qty' => 1,
                'category_id' => $category->id,
                'user_id' => $owner->id,
            ])
            ->assertRedirect(route('shop.index'));

        $product = Product::query()->where('sku', 'SPOOF-001')->firstOrFail();

        $this->assertSame($attacker->id, $product->user_id);
        $this->assertNotSame($owner->id, $product->user_id);
    }
}
