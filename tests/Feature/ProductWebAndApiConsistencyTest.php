<?php

declare(strict_types=1);

namespace Tests\Feature;

use App\Models\Category;
use App\Models\Product;
use App\Models\User;
use App\Services\ProductService;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Laravel\Sanctum\Sanctum;
use Mockery\MockInterface;
use Tests\TestCase;

class ProductWebAndApiConsistencyTest extends TestCase
{
    use RefreshDatabase;

    /**
     * Доводить, що вебформа та REST API викликають один і той самий
     * ProductService::create() і з однакового payload формують ідентичний
     * стан у БД (відрізняється лише унікальний SKU).
     */
    public function test_web_and_api_share_service_and_persist_identical_state(): void
    {
        $user = User::factory()->create();
        $category = Category::factory()->create();

        // Частковий мок: фіксуємо два виклики сервісу, але виконуємо реальний код.
        $this->partialMock(ProductService::class, function (MockInterface $mock): void {
            $mock->shouldReceive('create')->twice()->passthru();
        });

        $payload = [
            'name' => 'Спільний товар',
            'price' => 199.90,
            'stock_qty' => 12,
            'category_id' => $category->id,
            'description' => 'Однакові бізнес-дані для Web та API',
            'is_active' => true,
        ];

        // Канал 1 — Blade-форма (POST /shop).
        $this->actingAs($user)
            ->post(route('shop.store'), [...$payload, 'sku' => 'WEB-001'])
            ->assertRedirect(route('shop.index'));

        // Канал 2 — REST API (POST /api/v1/products).
        Sanctum::actingAs($user);
        $this->postJson('/api/v1/products', [...$payload, 'sku' => 'API-001'])
            ->assertCreated()
            ->assertJsonPath('data.sku', 'API-001');

        $web = Product::query()->where('sku', 'WEB-001')->firstOrFail();
        $api = Product::query()->where('sku', 'API-001')->firstOrFail();

        foreach (['name', 'price', 'stock_qty', 'category_id', 'description', 'is_active', 'user_id'] as $field) {
            $this->assertSame(
                $web->{$field},
                $api->{$field},
                "Поле {$field} має бути ідентичним для Web та API."
            );
        }

        $this->assertSame($user->id, $web->user_id);
        $this->assertSame(2, Product::count());
    }
}
