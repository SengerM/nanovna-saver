#  NanoVNASaver
#
#  A python program to view and export Touchstone data from a NanoVNA
#  Copyright (C) 2019, 2020  Rune B. Broberg
#  Copyright (C) 2020,2021 NanoVNA-Saver Authors
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation, either version 3 of the License, or
#  (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program.  If not, see <https://www.gnu.org/licenses/>.
import logging
from time import sleep
from .VNA import VNA
import pandas

logger = logging.getLogger(__name__)

class EasyVNA(VNA):
    """A more human-friendly interface for `VNA`."""
    def setSweep(self, start_stop:[float,float]=None, center_span:[float,float]=None):
        """Set the sweep frequencies in Hz."""
        if len({start_stop,center_span})==1 or (start_stop is not None and center_span is not None):
            raise ValueError('Specify one and only one of `start_stop` or `center_span`. ')
        if center_span is not None:
            start_stop = [center_span[0]-center_span[1], center_span[0]+center_span[1]]
        if start_stop is not None:
            start_stop = [f/100 for f in start_stop]
        super().setSweep(start=start_stop[0], stop=start_stop[1])

    def readValues(self, value) -> list[complex]:
        sleep(1) # To ensure there is at least 1 sweep available, otherwise it could fail if e.g. `self.setSweep` was just called.
        return super().readValues(value)

    def get_S_parameters(self, S11:bool=True, S21:bool=True)->pandas.DataFrame:
        """Return the S parameters in a pandas data frame with the following format:
        ```
                                       S11                 S21
        Frequency (Hz)
        2690499980     -0.189508+0.298081j  0.000191-0.000477j
        2690699980     -0.174737+0.305627j  0.000238-0.000429j
        2690899980     -0.159940+0.313823j  0.000217-0.000393j
        2691099980     -0.148229+0.314524j  0.000252-0.000507j
        2691299980     -0.135577+0.317689j  0.000219-0.000431j
        ...                            ...                 ...
        2709699980      0.104741+0.409373j -0.000006-0.000534j
        2709899980      0.121786+0.409463j -0.000010-0.000475j
        2710099980      0.131384+0.409204j  0.000037-0.000541j
        2710299980      0.152929+0.401829j  0.000006-0.000528j
        2710499980      0.164916+0.403366j  0.000043-0.000487j

        [101 rows x 2 columns]
        ```

        """
        data = {'Frequency (Hz)': self.read_frequencies()}
        if S11:
            data['S11'] = self.readValues('data 0')
        if S21:
            data['S21'] = self.readValues('data 1')
        return pandas.DataFrame(data).set_index('Frequency (Hz)')

    @property
    def idn(self):
        """Return a string to identify the device in a human-friendly format."""
        if not hasattr(self, '_idn'):
            model = self.readFirmware().split('\n')[0].split(' ')[-1]
            self._idn = model
            sn = self.getSerialNumber()
            if 'not recognised' not in sn.lower():
                self._idn += f', SN: {sn}'
        return self._idn

    def __enter__(self):
        self.connect()

    def __exit__(self, exc_type, exc_value, exc_traceback):
        self.disconnect()
