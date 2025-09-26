import sqlite3
from config import *
import matplotlib
matplotlib.use('Agg')  # чтобы можно было сохранять картинки без GUI
import matplotlib.pyplot as plt
import cartopy.crs as ccrs


class DB_Map():
    def __init__(self, database):
        self.database = database
    
    def create_user_table(self):
        conn = sqlite3.connect(self.database)
        with conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS users_cities (
                                user_id INTEGER,
                                city_id TEXT,
                                FOREIGN KEY(city_id) REFERENCES cities(id)
                            )''')
            conn.commit()

    def add_city(self, user_id, city_name):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM cities WHERE city=?", (city_name,))
            city_data = cursor.fetchone()
            if city_data:
                city_id = city_data[0]  
                conn.execute('INSERT INTO users_cities VALUES (?, ?)', (user_id, city_id))
                conn.commit()
                return 1
            else:
                return 0

    def select_cities(self, user_id):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute('''SELECT cities.city 
                            FROM users_cities  
                            JOIN cities ON users_cities.city_id = cities.id
                            WHERE users_cities.user_id = ?''', (user_id,))
            cities = [row[0] for row in cursor.fetchall()]
            return cities

    def get_coordinates(self, city_name):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute('''SELECT lat, lng
                            FROM cities  
                            WHERE city = ?''', (city_name,))
            coordinates = cursor.fetchone()
            return coordinates

    def create_grapf(self, path, cities):
        """Рисует карту с отмеченными городами"""
        fig = plt.figure(figsize=(8, 5))
        ax = plt.axes(projection=ccrs.PlateCarree())
        ax.stock_img()
        ax.coastlines()

        for city in cities:
            coords = self.get_coordinates(city)
            if coords:
                lat, lon = coords
                ax.plot(lon, lat, 'ro', markersize=6, transform=ccrs.PlateCarree())
                ax.text(lon + 1, lat + 1, city, fontsize=9, transform=ccrs.PlateCarree())

        plt.savefig(path, bbox_inches='tight')
        plt.close()

    def draw_distance(self, city1, city2, path="distance.png"):
        """Рисует карту и соединяет два города линией"""
        coords1 = self.get_coordinates(city1)
        coords2 = self.get_coordinates(city2)

        if not coords1 or not coords2:
            return None

        lat1, lon1 = coords1
        lat2, lon2 = coords2

        fig = plt.figure(figsize=(8, 5))
        ax = plt.axes(projection=ccrs.PlateCarree())
        ax.stock_img()
        ax.coastlines()

        ax.plot([lon1, lon2], [lat1, lat2], color='blue', linewidth=2, transform=ccrs.PlateCarree())
        ax.plot(lon1, lat1, 'ro', markersize=6, transform=ccrs.PlateCarree())
        ax.plot(lon2, lat2, 'ro', markersize=6, transform=ccrs.PlateCarree())
        ax.text(lon1 + 1, lat1 + 1, city1, fontsize=9, transform=ccrs.PlateCarree())
        ax.text(lon2 + 1, lat2 + 1, city2, fontsize=9, transform=ccrs.PlateCarree())

        plt.savefig(path, bbox_inches='tight')
        plt.close()
        return path


if __name__ == "__main__":
    m = DB_Map(DATABASE)
    m.create_user_table()
