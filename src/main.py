import pygame
from pathlib import Path
from skyfield.api import load, wgs84
from satelliteLoader import loadSatellite

ISS_URL = 'https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=tle'
TIANGONG_URL = 'https://celestrak.org/NORAD/elements/gp.php?CATNR=48274&FORMAT=tle'
BASE_DIRECTORY = Path(__file__).parent.parent
ISS_FILE = BASE_DIRECTORY / "cached_locations" / "ISS.txt"
TIANGONG_FILE = BASE_DIRECTORY / "cached_locations" / "TIANGONG.txt"

loadSatellite(ISS_URL, "ISS.txt")
loadSatellite(TIANGONG_URL, "Tiangong.txt")

issSatellite = load.tle_file(str(ISS_FILE))
tiangongSatellite = load.tle_file(str(TIANGONG_FILE))
iss = issSatellite[0]
tiangong = tiangongSatellite[0]

timeScale = load.timescale()

pygame.init()
# WIDTH, HEIGHT = 1500, 762
WIDTH, HEIGHT = 750, 381 
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Satellite Tracker")

# Load images
ASSETS_DIR = BASE_DIRECTORY / "assets"
world_map = pygame.image.load(str(ASSETS_DIR / "World_Map.gif"))
iss_icon = pygame.image.load(str(ASSETS_DIR / "ISS_Icon.gif"))
tiangong_icon = pygame.image.load(str(ASSETS_DIR / "Tiangong_Icon.gif"))

# Scale world map to screen size
world_map = pygame.transform.scale(world_map, (WIDTH, HEIGHT))

# Rotate icons 45 degrees
iss_icon_rotated = pygame.transform.rotate(iss_icon, 45)
tiangong_icon_rotated = pygame.transform.rotate(tiangong_icon, 45)

# Initialize font for name tags
font = pygame.font.SysFont(str(ASSETS_DIR / "Outfit-Regular.ttf"), 26)

WHITE = (255, 255, 255)

def lat_lon_to_screen(latitude, longitude, screen_width, screen_height):
    """Convert latitude/longitude to screen coordinates"""
    # Longitude: -180 to 180 maps to 0 to screen_width
    x = (longitude + 180) / 360 * screen_width
    # Latitude: 90 to -90 maps to 0 to screen_height (inverted because screen y increases downward)
    y = (90 - latitude) / 180 * screen_height
    return int(x), int(y)

running = True
clock = pygame.time.Clock()

while running:
    # Handle events - CRITICAL: pygame requires event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
    
    # Update satellite positions
    timeStamp = timeScale.now()
    issCoordinates = wgs84.geographic_position_of(iss.at(timeStamp))
    tiangongCoordinates = wgs84.geographic_position_of(tiangong.at(timeStamp))
    
    # Convert coordinates to screen positions
    iss_x, iss_y = lat_lon_to_screen(
        issCoordinates.latitude.degrees,
        issCoordinates.longitude.degrees,
        WIDTH, HEIGHT
    )
    tiangong_x, tiangong_y = lat_lon_to_screen(
        tiangongCoordinates.latitude.degrees,
        tiangongCoordinates.longitude.degrees,
        WIDTH, HEIGHT
    )
    
    # Draw background
    screen.blit(world_map, (0, 0))
    
    # Draw satellite icons (centered on their coordinates)
    iss_rect = iss_icon_rotated.get_rect(center=(iss_x, iss_y))
    tiangong_rect = tiangong_icon_rotated.get_rect(center=(tiangong_x, tiangong_y))
    screen.blit(iss_icon_rotated, iss_rect)
    screen.blit(tiangong_icon_rotated, tiangong_rect)
    
    # Draw name tags above icons
    iss_text = font.render("ISS", True, WHITE)
    tiangong_text = font.render("Tiangong", True, WHITE)
    
    # Position text above icons (offset by icon height)
    iss_text_rect = iss_text.get_rect(center=(iss_x, iss_y - iss_icon_rotated.get_height() // 2 - 15))
    tiangong_text_rect = tiangong_text.get_rect(center=(tiangong_x, tiangong_y - tiangong_icon_rotated.get_height() // 2 - 15))
    
    screen.blit(iss_text, iss_text_rect)
    screen.blit(tiangong_text, tiangong_text_rect)
    
    # Update display - CRITICAL: must update/flip to show changes
    pygame.display.flip()
    
    # Limit frame rate to prevent excessive CPU usage
    clock.tick(60)

pygame.quit()