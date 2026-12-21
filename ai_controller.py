import random


class AIController:
    def __init__(self, aggro=0.5, block_chance=0.2):
        self.aggro = aggro
        self.block_chance = block_chance
        self.think_timer = 0.0
        self.move_dir = 0
        self.want_block = False

    def update(self, dt, ai_fighter, target_fighter, assets, effects=None, sfx_enabled=True):
        if ai_fighter.state in ("ko", "hit"):
            self.move_dir = 0
            self.want_block = False
            return

        ai_fighter.facing = -1 if target_fighter.x < ai_fighter.x else 1
        dist = abs(target_fighter.x - ai_fighter.x)

        if ai_fighter.state in ("punch", "kick", "special", "hidden"):
            self.move_dir = 0
            self.want_block = False
            return

        self.think_timer -= dt
        if self.think_timer <= 0:
            self.think_timer = 0.14 if ai_fighter.boss_phase2 else random.uniform(0.18, 0.34)
            r = random.random()

            if target_fighter.state in ("punch", "kick", "special", "hidden") and dist < 135:
                if r < self.block_chance:
                    self.move_dir = 0
                    self.want_block = True
                    return

            self.want_block = False
            if dist > 98:
                self.move_dir = ai_fighter.facing
            else:
                self.move_dir = 0
                if ai_fighter.energy >= 100 and r < 0.72:
                    ai_fighter.trigger_attack("special", assets, effects, sfx_enabled)
                elif ai_fighter.energy >= 60 and ai_fighter.is_boss and r < 0.55:
                    ai_fighter.trigger_attack("hidden", assets, effects, sfx_enabled)
                elif r < self.aggro * 0.5:
                    ai_fighter.trigger_attack("punch", assets, effects, sfx_enabled)
                elif r < self.aggro * 0.9:
                    ai_fighter.trigger_attack("kick", assets, effects, sfx_enabled)
                elif r < self.aggro + 0.1:
                    self.move_dir = -ai_fighter.facing
                else:
                    self.want_block = True
